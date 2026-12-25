import assert from 'node:assert/strict'
import { createReader, networks } from '../../../../sdk.ts'

const chains = ['bsc', 'bsc-testnet', 'opbnb', 'opbnb-testnet']
const operations = [
  ['height', 2, reader => reader.read('eth_blockNumber')],
  ['header', 2, reader => reader.read('eth_getBlockByNumber', ['latest', false])],
  ['balance', 5, reader => reader.observe('0x' + '00'.repeat(20))],
]
const offlineFault = new Error('synthetic transport stopped')
const stopped = new Error('batch is stopped')

function reply(chain, body) {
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

function sharedStop({ suppressLateReply }) {
  let closed = false
  return io => async body => {
    if (closed) throw stopped
    try {
      const response = await io(body)
      if (closed && suppressLateReply) throw stopped
      return response
    } catch (error) {
      closed = true
      throw error
    }
  }
}

async function trial(mode, chain, operation, pauseAt) {
  let calls = 0
  let halted = false
  let callsAfterHalt = 0
  const release = Promise.withResolvers()
  const paused = Promise.withResolvers()
  const wrap = mode === 'sdk' ? io => io : sharedStop({ suppressLateReply: mode === 'both' })
  const sibling = createReader(chain, wrap(async body => {
    if (halted) callsAfterHalt++
    if (calls++ === pauseAt) {
      paused.resolve()
      await release.promise
    }
    return reply(chain, body)
  }))
  const failing = createReader(chain, wrap(async () => {
    halted = true
    throw offlineFault
  }))
  const finished = operation(sibling).then(() => true, error => {
    assert.equal(error, stopped)
    return false
  })
  await paused.promise
  await assert.rejects(failing.read('eth_blockNumber'), error => error === offlineFault)
  release.resolve()
  const completedAfterHalt = Number(await finished)
  return { calls, callsAfterHalt, completedAfterHalt }
}

const result = {}
for (const mode of ['sdk', 'before', 'both']) {
  const counts = { conditions: 0, alreadyDispatched: 0, callsAfterHalt: 0, completedAfterHalt: 0 }
  for (const chain of chains) {
    for (const [, stepCount, operation] of operations) {
      for (let pauseAt = 0; pauseAt < stepCount; pauseAt++) {
        const observed = await trial(mode, chain, operation, pauseAt)
        assert.equal(observed.calls, mode === 'sdk' ? stepCount : pauseAt + 1)
        assert.equal(observed.callsAfterHalt, mode === 'sdk' ? stepCount - pauseAt - 1 : 0)
        assert.equal(observed.completedAfterHalt,
          Number(mode === 'sdk' || (mode === 'before' && pauseAt + 1 === stepCount)))
        counts.conditions++
        counts.alreadyDispatched++
        counts.callsAfterHalt += observed.callsAfterHalt
        counts.completedAfterHalt += observed.completedAfterHalt
      }
    }
    for (const [, stepCount, operation] of operations) {
      let calls = 0
      const io = async body => {
        calls++
        return reply(chain, body)
      }
      const wrap = mode === 'sdk' ? input => input : sharedStop({ suppressLateReply: mode === 'both' })
      await operation(createReader(chain, wrap(io)))
      assert.equal(calls, stepCount)
    }
  }
  result[mode] = counts
}

console.log(JSON.stringify(result, null, 2))
