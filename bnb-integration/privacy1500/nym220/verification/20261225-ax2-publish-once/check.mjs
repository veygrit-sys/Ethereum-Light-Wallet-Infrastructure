import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const file = process.argv[2]
const raw = readFileSync(file)
const blob = createHash('sha1').update('blob ' + raw.length + '\0').update(raw).digest('hex')
assert.equal(blob, 'c2aee63ddc464de78a5e39174786fc9477da7b46')
const { createReader, networks } = await import(pathToFileURL(file).href)
const chains = ['bsc', 'bsc-testnet', 'opbnb', 'opbnb-testnet']
const actions = [
  r => r.read('eth_blockNumber'),
  r => r.read('eth_getBlockByNumber', ['latest', false]),
  r => r.observe('0x' + '00'.repeat(20)),
]

function sample(chain, run) {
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
  return run(createReader(chain, io))
}

function displayLog(mode) {
  const seen = new Set()
  let generation = 0n
  let live = true
  return {
    issue: key => ({ key, generation }),
    stop: () => { live = false },
    reopen: () => {
      generation++
      live = true
      if (mode === 'forget_on_reopen') seen.clear()
    },
    publish: ticket => {
      if (!live || ticket.generation !== generation) return false
      if (mode !== 'generation_only' && seen.has(ticket.key)) return false
      seen.add(ticket.key)
      return true
    },
  }
}

async function trial(mode, chain, operation, schedule) {
  const log = displayLog(mode)
  const first = { ...log.issue('op-a'), result: await sample(chain, operation) }
  let retry
  const keyCounts = new Map()
  for (const step of schedule) {
    if (step === 'stop') log.stop()
    else if (step === 'reopen') {
      log.reopen()
      retry = { ...log.issue('op-a'), result: await sample(chain, operation) }
    } else {
      let ticket
      if (step === 'first') ticket = first
      else if (step === 'retry') ticket = retry
      else ticket = { ...log.issue('op-b'), result: await sample(chain, operation) }
      assert.ok(ticket.result)
      if (log.publish(ticket)) keyCounts.set(ticket.key, (keyCounts.get(ticket.key) ?? 0) + 1)
    }
  }
  assert.equal(keyCounts.get('op-b') ?? 0, Number(schedule.includes('other')))
  return keyCounts.get('op-a') ?? 0
}

const scenarios = {
  sameGeneration: ['first', 'first', 'other'],
  oldFirst: ['first', 'stop', 'reopen', 'first', 'retry', 'other', 'retry'],
  freshFirst: ['stop', 'reopen', 'retry', 'first', 'retry', 'other'],
  staleFirst: ['stop', 'reopen', 'first', 'retry', 'other', 'retry'],
  closed: ['stop', 'first'],
}
const result = { blob, cases: {} }
for (const mode of ['generation_only', 'forget_on_reopen', 'stable_ledger']) {
  result.cases[mode] = {}
  for (const [scenario, schedule] of Object.entries(scenarios)) {
    let doubled = 0
    let accepted = 0
    for (const chain of chains) for (const action of actions) {
      const output = await trial(mode, chain, action, schedule)
      const expect = scenario === 'closed' ? 0
        : mode === 'generation_only' ? (scenario === 'oldFirst' ? 3 : 2)
        : mode === 'forget_on_reopen' && scenario === 'oldFirst' ? 2
        : 1
      assert.equal(output, expect)
      doubled += Number(output > 1)
      accepted += output
    }
    result.cases[mode][scenario] = { conditions: 12, duplicate_conditions: doubled, accepted }
  }
}
console.log(JSON.stringify(result, null, 2))
