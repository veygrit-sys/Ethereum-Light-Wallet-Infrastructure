import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const file = process.argv[2]
const raw = readFileSync(file)
const hash = createHash('sha1').update('blob ' + raw.length + '\0').update(raw).digest('hex')
assert.equal(hash, 'c2aee63ddc464de78a5e39174786fc9477da7b46')
const { createReader, networks } = await import(pathToFileURL(file).href)
const chains = ['bsc', 'bsc-testnet', 'opbnb', 'opbnb-testnet']
const operations = [
  r => r.read('eth_blockNumber'),
  r => r.read('eth_getBlockByNumber', ['latest', false]),
  r => r.observe('0x' + '00'.repeat(20)),
]

function sample(chain, operations) {
  const io = async body => {
    const { id, method } = JSON.parse(body)
    const block = { number: '0x1', hash: '0x' + '11'.repeat(32), stateRoot: '0x' + '22'.repeat(32) }
    const results = {
      eth_chainId: '0x' + networks[chain].chainId.toString(16),
      eth_getBlockByNumber: block,
      eth_blockNumber: '0x1',
      eth_getBalance: '0x1',
    }
    return JSON.stringify({ jsonrpc: '2.0', id, result: results[method] })
  }
  return operations(createReader(chain, io))
}

function admissionWindow(generationAware) {
  let live = true
  let generation = 0n
  return {
    admit: () => {
      assert.ok(live)
      return generation
    },
    stop: () => { live = false },
    reopen: () => {
      assert.ok(!live)
      generation++
      live = true
    },
    commit: (gen, result, sink) => {
      if (live && (!generationAware || generation === gen)) {
        sink.push(result)
      }
    }
  }
}

const cases = ['PSR', 'SPR', 'SRP'] // Stop precedes Reopen.
const result = { sdk_blob: hash, mock_only: true, perOrder: {}, freshAfterReopen: {} }
for (const aware of [false, true]) {
  const mode = aware ? 'generation' : 'open_only'
  result.perOrder[mode] = Object.fromEntries(cases.map(x => [x,{ count: 0, displayed: 0 }]))
  result.freshAfterReopen[mode] = 0
  for (const chain of chains) for (const operation of operations) {
    for (const order of cases) {
      const gate = admissionWindow(aware)
      const admitted = gate.admit()
      const sdkOutput = await sample(chain, operation)
      const displayed = []
      for (const event of order) {
        if (event === 'S') gate.stop()
        if (event === 'R') gate.reopen()
        if (event === 'P') gate.commit(admitted, sdkOutput, displayed)
      }
      const expected = order === 'PSR' || (order === 'SRP' && !aware)
      assert.equal(displayed.length, Number(expected))
      result.perOrder[mode][order].count++
      result.perOrder[mode][order].displayed += displayed.length
    }
    const gate = admissionWindow(aware)
    gate.stop()
    gate.reopen()
    const admitted = gate.admit()
    const output = await sample(chain, operation)
    const shown = []
    gate.commit(admitted, output, shown)
    assert.equal(shown.length, 1)
    result.freshAfterReopen[mode]++
  }
}

console.log(JSON.stringify(result, null, 2))
