// Standalone evidence check for two specific Ethereum blocks. No RPC, clock or project imports.
import assert from 'node:assert/strict'
import {createHash, getHashes} from 'node:crypto'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'

import {gunzipSync} from 'node:zlib'

function load(file, sha) {
  const raw = readFileSync(new URL(file, import.meta.url))
  assert.equal(createHash('sha256').update(raw).digest('hex'), sha, 'fixture digest')
  return JSON.parse((file.endsWith('.gz') ? gunzipSync(raw) : raw).toString('utf8'))
}
const data = load('./vector.json', '3bf8ca13e421fb10e2d5cc9dd51f6a5ab5c19027e43f39b8f717eae1c0b97eb0')
const pinned = '0xc8f38bc13c886ee7dbeaa370b9796cf88392f71109c19fc4559ffd2aa7b44a70'
// The optional Python path works on Node builds lacking Keccak in OpenSSL.
const builtin = getHashes().includes('keccak-256') && !process.argv.includes('--python')
const memo = new Map()
function prime(inputs) {
  if (builtin) return
  const keys = [...new Set(inputs.map(b => b.toString('hex')))].filter(k => !memo.has(k))
  if (!keys.length) return
  const code = [
    'import sys',
    'from Crypto.Hash import keccak',
    'for row in sys.stdin:',
    '    h = keccak.new(digest_bits=256, data=bytes.fromhex(row))',
    '    sys.stdout.buffer.write(h.digest())'
  ].join('\n')
  const out = execFileSync(process.env.PYTHON || 'python3', ['-B', '-c', code], {input: keys.join('\n')})
  assert.equal(out.length, keys.length * 32)
  keys.forEach((k, i) => memo.set(k, out.subarray(i * 32, (i + 1) * 32)))
}
function digest(input) {
  if (builtin) return createHash('keccak-256').update(input).digest()
  prime([input])
  return memo.get(input.toString('hex'))
}
function bytes(s, count) {
  assert(/^0x(?:[0-9a-f]{2})+$/.test(s), 'expected hex bytes')
  const raw = Buffer.from(s.slice(2), 'hex')
  if (count !== undefined) assert.equal(raw.length, count)
  return raw
}
function quantity(b) {
  assert(b.length <= 32 && b[0] !== 0)
  return b.length ? BigInt('0x' + b.toString('hex')) : 0n
}

// Only flat RLP lists and byte strings occur in this sample.
function item(b, offset, list) {
  assert(offset < b.length)
  const lead = b[offset++]
  assert.equal(lead >= 192, list, 'unexpected RLP type')
  if (lead < 128) return [b.subarray(offset - 1, offset), offset]
  let length = lead - (list ? 192 : 128)
  if (length > 55) {
    const width = length - 55
    assert(width <= 4 && offset + width <= b.length && b[offset] !== 0)
    length = b.readUIntBE(offset, width)
    assert(length >= 56)
    offset += width
  }
  assert(offset + length <= b.length)
  assert(list || length !== 1 || b[offset] >= 128)
  return [b.subarray(offset, offset + length), offset + length]
}
function flat(b) {
  const [body, end] = item(b, 0, true)
  assert.equal(end, b.length)
  const result = []
  for (let p = 0; p < body.length;) {
    const [field, next] = item(body, p, false)
    result.push(field)
    p = next
  }
  return result
}

// The sample uses hash-linked branches, extensions and leaves.
// Unsupported shapes fail explicitly, rather than returning a partial result.
function lookup(root, key, path) {
  const route = digest(key).toString('hex')
  assert(path.length >= 1 && path.length <= 65)
  let reference = root, depth = 0
  for (let i = 0; i < path.length; ++i) {
    const raw = bytes(path[i])
    assert(digest(raw).equals(reference), 'hash reference mismatch')
    const fields = flat(raw)
    if (fields.length === 17) {
      assert(depth < route.length && fields[16].length === 0)
      reference = fields[parseInt(route[depth++], 16)]
      assert.equal(reference.length, 32, 'unsupported child reference')
      continue
    }
    assert.equal(fields.length, 2)
    const compact = fields[0].toString('hex')
    const type = parseInt(compact[0], 16)
    assert(type >= 0 && type <= 3)
    if (!(type & 1)) assert.equal(compact[1], '0', 'nonzero padding nibble')
    const segment = compact.slice(type & 1 ? 1 : 2)
    if (type < 2) {
      assert(segment.length > 0 && route.startsWith(segment, depth), 'extension path')
      depth += segment.length
      reference = fields[1]
      assert.equal(reference.length, 32, 'expected hashed child')
      continue
    }
    assert.equal(i, path.length - 1, 'unused nodes')
    assert.equal(depth + segment.length, route.length)
    return segment === route.slice(depth) ? fields[1] : null
  }
  throw new Error('incomplete path')
}

function evaluate(v, panel = false) {
  const anchor = v.height === 26682736 ? pinned : '0x60030ab73e37f277608abc9557691598b621d2cf0de4004da5fe0cbad0f9dfe4'
  assert.equal(v.blockHash, anchor)
  const headerBytes = bytes(v.headerRlp)
  assert(digest(headerBytes).equals(bytes(anchor, 32)), 'header differs from pinned hash')
  const header = flat(headerBytes)
  assert.equal(header.length, 21)
  assert(v.height === 26682736 || (panel && v.height === 26682808))
  assert.equal(quantity(header[8]), BigInt(v.height))
  assert(header[3].equals(bytes(v.stateRoot, 32)), 'state root mismatch')
  assert.equal(v.accounts.length, panel ? 64 : 3)
  assert.equal(new Set(v.accounts.map(a => a.address)).size, v.accounts.length)
  const nodes = [], balances = [], slots = []
  for (const a of v.accounts) {
    nodes.push(...a.proof)
    const record = lookup(header[3], bytes(a.address, 20), a.proof)
    const account = record !== null ? flat(record) : null
    if (account) {
      assert.equal(account.length, 4)
      assert.equal(account[2].length, 32)
      assert.equal(account[3].length, 32)
    }
    const wei = account ? quantity(account[1]).toString() : null
    assert.equal(wei ?? '0', a.heliosWei, 'balance differs from recorded Helios value')
    balances.push(wei)
    const requests = a.slots ?? (a.slot ? [a.slot] : [])
    assert.equal(new Set(requests.map(s => s.key)).size, requests.length)
    for (const s of requests) {
      assert(account)
      nodes.push(...s.proof)
      const stored = lookup(account[2], bytes(s.key, 32), s.proof)
      assert(stored !== null)
      const [content, end] = item(stored, 0, false)
      assert.equal(end, stored.length)
      const value = quantity(content).toString()
      assert.equal(value, s.heliosValue, 'storage differs from recorded Helios value')
      slots.push(value)
    }
  }
  if (panel) {
    assert.equal(slots.length, 7)
    assert.equal(balances.filter(s => s === null).length, 1)
    assert.equal(balances.filter(s => s === '0').length, v.height === 26682736 ? 12 : 15)
  } else {
    assert(BigInt(balances[0]) > 0n && balances[1] === '0' && balances[2] === null)
    assert.deepEqual(slots, ['2601465'])
  }
  const distinct = [...new Set(nodes)]
  const size = values => values.reduce((sum, el) => sum + bytes(el).length, 0)
  return {height: v.height, heliosMatches: balances.length + slots.length,
          balancesWei: balances, storageValues: slots, visits: nodes.length,
          distinct: distinct.length, repeatedBytes: size(nodes), uniqueBytes: size(distinct),
          savedBytes: size(nodes) - size(distinct)}
}
const batch = process.argv.includes('--full') ?
  load('./panel.json.gz', '7bd62fc4f5e7f176899ea57de4b23ce31481a9f8b426d3c590dbb747ffdea0ca') : null
if (!builtin) {
  const all = JSON.stringify([data, batch]).match(/0x(?:[0-9a-f]{2})+/g)
  prime(all.map(s => bytes(s)))
}
const result = evaluate(data)
const controls = [
  [v => { v.stateRoot = '0x' + '00'.repeat(32) }, /state root mismatch/],
  [v => { v.accounts[0].heliosWei = '0' }, /balance differs/],
  [v => { v.accounts[0].slot.heliosValue = '0' }, /storage differs/],
  [v => { v.accounts[1].proof.pop() }, /incomplete path/],
  [v => { v.accounts[2].proof[0] = '0x00' }, /hash reference mismatch/]
]
for (const [change, message] of controls) {
  const v = structuredClone(data)
  change(v)
  assert.throws(() => evaluate(v), message)
}
let report = {status:'PASS', ...result, negativeChecks: controls.length}
if (batch) {
  assert.equal(batch.client, data.client)
  assert.equal(batch.captureSha256, data.captureSha256)
  const bank = batch.nodes
  const references = new Set()
  const resolve = i => {
    assert(Number.isSafeInteger(i) && i >= 0 && i < bank.length)
    references.add(i)
    return bank[i]
  }
  const blocks = batch.blocks
  assert.deepEqual(blocks.map(b => b.height), [26682736, 26682808])
  const keys = b => b.accounts.map(a => [a.address, ...a.slots.map(s => s.key)])
  assert.deepEqual(keys(blocks[0]), keys(blocks[1]))
  const sums = blocks.map(b => {
    for (const a of b.accounts) {
      a.proof = a.proof.map(resolve)
      for (const s of a.slots) s.proof = s.proof.map(resolve)
    }
    return evaluate(b, true)
  })
  assert.equal(references.size, bank.length)
  const changes = key => sums[0][key].filter((a, i) => a !== sums[1][key][i]).length
  report = {status:'PASS', heliosMatches: sums.reduce((t, e) => t + e.heliosMatches, 0),
    changedBalances: changes('balancesWei'), changedSlots: changes('storageValues'),
    negativeChecksOnSubset: controls.length,
    blocks: sums.map(({balancesWei, storageValues, ...counts}) => ({
      ...counts, provenAbsent: balancesWei.filter(b => b === null).length,
      existingWithZero: balancesWei.filter(b => b === '0').length, slots: storageValues.length
    }))}
}
console.log(JSON.stringify(report, null, 2))
