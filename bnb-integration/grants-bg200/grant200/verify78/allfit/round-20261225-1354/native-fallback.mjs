import assert from 'node:assert/strict'
import { performance } from 'node:perf_hooks'
import { fastJson, controlJson } from '../../tenfold/native/index.mjs'
import { detailed } from '../../tenfold/sdk.mjs'

const cases = ['canonical', 'late-refusal', 'late-extra-field', 'late-field-order',
  'second-recipient', 'opaque-ids', 'large-integer']
const n = 100000, cap = 4899988
function fixture(name) {
  const p = {chain: 56, asset: '0x' + '1'.repeat(40), agent: 'a', version: 'v1',
    from: 0, until: 100, revoked: false, limit: '0', single: '97', recipients: ['m']}
  const rows = Array.from({length: n}, (_, i) => ({chain: p.chain, asset: p.asset, agent: p.agent,
    version: p.version, recipient: 'm', id: String(i), units: String(1 + i * 43 % 97)}))
  let sum = rows.reduce((a, x) => a + Number(x.units), 0)
  assert.equal(sum, cap)
  const last = rows.at(-1)
  if (name === 'late-refusal') sum--
  if (name === 'late-extra-field') last.memo = 'retain me'
  if (name === 'late-field-order') rows[n-1] = {units: last.units, ...last}
  if (name === 'second-recipient') {
    p.recipients.push('other')
    last.recipient = 'other'
  }
  if (name === 'opaque-ids') for (const r of rows) r.id = 'order-' + r.id
  if (name === 'large-integer') {
    last.units = '9007199254740993'
    p.single = last.units
    p.limit = String(BigInt(sum) - BigInt(1 + (n-1) * 43 % 97) + BigInt(last.units))
  } else p.limit = String(sum)
  return Buffer.from(JSON.stringify({p, rows}))
}
function js(input) {
  const {p, rows} = JSON.parse(input)
  return Buffer.from(JSON.stringify(detailed(p, rows, 0)))
}
for (const name of cases) {
  const input = fixture(name)
  const expected = js(input)
  let count = 0
  class Probe {
    reserve(_, units) { this.used = (this.used ?? 0n) + units; count++ }
    spent() { return this.used ?? 0n }
  }
  assert(controlJson(input, Probe).equals(expected))
  assert.equal(count, name === 'canonical' ? n : 0)
  const answer = JSON.parse(expected)
  assert.equal(answer.reserved.length, name === 'late-refusal' ? n-1 : n)
  if (name === 'late-extra-field') assert.equal(answer.reserved.at(-1).memo, 'retain me')
  const workers = [js, fastJson], elapsed = [[], []]
  for (let i = 0; i < 3; i++) for (const m of [i%2, 1-i%2]) {
    const start = performance.now()
    const result = workers[m](input)
    elapsed[m].push(performance.now() - start)
    assert(result.equals(expected))
  }
  console.log(JSON.stringify({name, rows: n, nativeRows: count, accepted: answer.reserved.length,
    bytesIn: input.length, bytesOut: expected.length, milliseconds: elapsed}))
}
