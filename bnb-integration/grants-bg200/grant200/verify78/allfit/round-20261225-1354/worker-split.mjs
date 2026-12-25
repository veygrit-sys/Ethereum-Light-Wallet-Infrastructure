import { registerHooks } from 'node:module'
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { performance } from 'node:perf_hooks'
import assert from 'node:assert/strict'
import { review } from './review.mjs'
import { review as split } from './split.mjs'
import { detailed, compact } from '../compact.mjs'

const [method, amountKind, idKind, workload, includeIO] = process.argv.slice(2)
const folder = resolve(process.env.BNB_BUDGET_SOURCE)
const fixed = '0x' + '1'.repeat(40)
const budget = pathToFileURL(resolve(folder, 'budget.ts')).href
for (const [path, expected] of [
  [resolve(folder, 'budget.ts'), '3854d0e7b717812cc5fbc95970fd7aeb53d229c0'],
  [resolve(folder, 'errors.ts'), '0eaf98e250f8e1f001596f7a737d1270de4fcc01'],
  ['../compact.mjs', '0368bcc236c68116c7dd43ff01785b6fad0cc6a4'],
  ['../../performance/optimized.mjs', '23e8da3c7af8a40729b3f2c0b04cf9c76cae9a57'],
]) {
  const bytes = readFileSync(path)
  assert.equal(createHash('sha1').update('blob ' + bytes.length + '\0').update(bytes).digest('hex'), expected)
}
const shim = 'data:text/javascript,' + encodeURIComponent(
  'export function getAddress(x){if(x!==' + JSON.stringify(fixed) + ')throw Error("outside fixture");return x}')
const hook = registerHooks({resolve(spec, context, next) {
  if (context.parentURL === budget) {
    if (spec === 'viem') return {url: shim, shortCircuit: true}
    if (spec === './errors.js') return {url: pathToFileURL(resolve(folder, 'errors.ts')).href, shortCircuit: true}
  }
  return next(spec, context)
}})
const {SessionBudgetTracker} = await import(budget)
hook.deregister()

function fixture(count) {
  const take = workload === 'half' ? count / 2 : workload === 'late' ? count - 1 : count
  const amounts = Array.from({length: count}, (_, i) => amountKind === 'unit' ? 1 : 1 + i * 43 % 97)
  const cap = amounts.slice(0, take).reduce((a, b) => a + b, 0)
  const p = {chain: 56, asset: fixed, agent: 'a', version: 'v1', from: 0, until: 100,
    revoked: false, limit: String(cap), single: '97', recipients: ['m']}
  const rows = amounts.map((u, i) => ({...p, id: idKind === 'opaque' ? 'invoice-' + i : String(i),
    recipient: 'm', units: String(u)}))
  return {p, rows}
}

function sdk(p, rows) {
  const cap = BigInt(p.limit)
  const tracker = new SessionBudgetTracker({[fixed]: cap})
  const detailedOutput = method === 'sdk-detailed'
  const verdicts = Buffer.alloc(rows.length)
  const results = detailedOutput ? new Array(rows.length) : null
  const reserved = detailedOutput ? [] : null
  for (let i = 0; i < rows.length; i++) {
    const row = rows[i]
    try {
      tracker.reserve(row.asset, BigInt(row.units))
      verdicts[i] = 1
      if (detailedOutput) {
        results[i] = {state: 'within_declared_budget',
          remaining: String(cap - tracker.spent(row.asset)), action: false}
        reserved.push(row)
      }
    } catch (err) {
      if (err.name !== 'X402BudgetExhaustedError') throw err
      if (detailedOutput) results[i] = {state: 'hold', reason: 'budget', action: false}
    }
  }
  return detailedOutput ? {results, reserved} : verdicts
}

function run({p, rows}) {
  if (method.startsWith('sdk')) return sdk(p, rows)
  if (method === 'compact') return Buffer.from(compact(p, rows, 0).verdicts.buffer)
  return (method === 'new' ? review : method === 'split' ? split : detailed)(p, rows, 0)
}

function runTimed(input) {
  const res = run(includeIO === 'io' ? JSON.parse(input) : input)
  if (includeIO === 'io') return JSON.stringify(res)
  if (Buffer.isBuffer(res)) return res
  const verdicts = Buffer.alloc(res.results.length)
  for (let i = 0; i < verdicts.length; i++) {
    verdicts[i] = Number(res.results[i].state === 'within_declared_budget')
  }
  return {res, verdicts}
}

const warm = fixture(1000)
const warmInput = includeIO === 'io' ? JSON.stringify(warm) : warm
for (let i = 0; i < 3; i++) runTimed(warmInput)
const data = fixture(100000)
const input = includeIO === 'io' ? JSON.stringify(data) : data
const start = performance.now()
const result = runTimed(input)
const ms = performance.now() - start
const peakKiB = process.resourceUsage().maxRSS
const parsed = includeIO === 'io' ? JSON.parse(result) : (result.res ?? result)
const detailedOutput = !Buffer.isBuffer(parsed)
assert.equal(detailedOutput ? parsed.results.length : parsed.length, data.rows.length)
let remaining = BigInt(data.p.limit), accepted = 0
for (const [i, row] of data.rows.entries()) {
  const units = BigInt(row.units)
  const ok = units <= remaining
  if (ok) remaining -= units
  if (detailedOutput) {
    const entry = parsed.results[i]
    assert.equal(entry.action, false)
    if (ok) {
      assert.equal(entry.state, 'within_declared_budget')
      assert.equal(entry.remaining, String(remaining))
      if (includeIO === 'io') assert.deepEqual(parsed.reserved[accepted], row)
      else assert.equal(parsed.reserved[accepted], row)
    } else {
      assert.equal(entry.state, 'hold')
      assert.equal(entry.reason, 'budget')
    }
    if (result.verdicts) assert.equal(result.verdicts[i], Number(ok))
  } else assert.equal(parsed[i], Number(ok))
  if (ok) accepted++
}
if (detailedOutput) assert.equal(parsed.reserved.length, accepted)
console.log(JSON.stringify({method, amountKind, idKind, workload, includeIO, ms, peakKiB,
  accepted, rows: data.rows.length, mismatches: 0,
  outputBytes: includeIO === 'io' ? Buffer.byteLength(result) : null}))
