// Exercise the pinned application adapter with a checked P packet per batch.
// Only the fixture loader supplies trust. A held read is not an absent account.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {fileURLToPath, pathToFileURL} from 'node:url'

const [tmp, python] = process.argv.slice(2)
const meta = JSON.parse(readFileSync(0, 'utf8'))
const {createRecovery} = await import(pathToFileURL(join(tmp, 'recovery.mjs')).href)
const script = fileURLToPath(new URL('./replay.py', import.meta.url))
const packet = (block, n) => readFileSync(join(tmp, block + '-' + n + '.bin'))
const key = q => JSON.stringify([q.address, q.slot])
const reply = (ticket, proof, context = ticket.context) => ({context, proof})
const [anchor] = meta.contexts
const matching = {finalized:anchor, committed:anchor}
const make = (readTrust, verify) => createRecovery({
  chainId:1, readTrust, verifiers:new Map([['offline-p', verify]])
})

function verifier(block, n) {
  // Cache the decode of the exact bytes only within this block and cache prefix.
  const batches = []
  function unpack(bytes) {
    const existing = batches.find(b => b.raw.equals(bytes))
    if (existing) return existing
    const args = ['-I', '-B', script, '--receive', tmp, String(block), String(n)]
    const batch = JSON.parse(execFileSync(python, args, {input:bytes}))
    batch.raw = Buffer.from(bytes)
    if (!batch.reject) {
      batch.values = new Map(batch.fields.map(([address,slot,v]) => [key({address,slot}),v]))
      assert.equal(batch.values.size,71)
    }
    batches.push(batch)
    return batch
  }
  async function verify(context, bytes) {
    const batch = unpack(bytes)
    if (batch.reject || !Object.keys(batch.context).every(k => context[k] === batch.context[k]))
      return {ok:false}
    if (!batch.values.has(key(context))) return {ok:false}
    const v = batch.values.get(key(context))
    return {ok:true, value:v === null ? null : BigInt(v)}
  }
  return {unpack,verify}
}

function checkRead(record, query, v) {
  assert(record)
  assert.equal(key(record.context),key(query))
  assert.equal(record.value,v === null ? null : BigInt(v))
}

const outcomes = []
for (const f of meta.frames) {
  const bytes = packet(f.block,f.cached)
  assert.equal(bytes.length, f.bytes)
  const {unpack, verify} = verifier(f.block,f.cached)
  const batch = unpack(bytes)
  // Compare against saved numeric fields separately, including an absent balance as zero.
  assert.deepEqual(batch.fields.map(([a,k,v]) => [a,k,v ?? '0']), meta.reference[f.block])
  const rec = make(() => meta.tags[f.block] === 'finalized'
    ? matching : {finalized:null, committed:anchor}, verify)
  let allowed=0, held=0, zero=0, absent=0
  for (const [address,slot,v] of batch.fields) {
    const q = {address,slot}
    const start = rec.begin(q,false)
    if (start.status === 'withheld') {
      assert.equal(rec.read(),null)
      held++
      continue
    }
    assert.equal(start.status,'fetch')
    assert.equal((await rec.accept(start.ticket,reply(start.ticket,bytes))).status,'verified')
    const record = rec.read()
    checkRead(record,q,v)
    allowed++
    if (slot === null && record.value === 0n) zero++
    if (slot === null && record.value === null) absent++
  }
  assert.deepEqual([allowed,held,zero,absent],f.block ? [0,71,0,0] : [71,0,12,1])
  outcomes.push({...f, matched:batch.values.size, allowed, held, zero, absent})
}

const full = packet(0,0), delta = packet(0,32)
const missing = verifier(0,0)
assert.equal(missing.unpack(delta).reject,'cache miss')
const rows = missing.unpack(full).fields
let recovered=0, held=0
for (const [address,slot,v] of rows) {
  const q = {address,slot}
  for (const success of [true,false]) {
    const rec = make(() => matching, missing.verify)
    const first = rec.begin(q,true)
    const next = await rec.accept(first.ticket,reply(first.ticket,delta))
    assert.equal(next.status,'fetch')
    assert.equal(rec.read(),null)
    const last = await rec.accept(next.ticket,reply(next.ticket,success ? full : Buffer.alloc(0)))
    if (success) {
      assert.equal(last.status,'verified')
      checkRead(rec.read(),q,v)
      recovered++
    } else {
      assert.equal(last.status,'withheld')
      assert.equal(rec.read(),null)
      held++
    }
  }
}
assert.deepEqual([recovered,held],[71,71])

const [address,slot,v] = rows[0], query = {address,slot}
const controls = {}
async function control(name,bytes,change,expected) {
  const rec = make(() => matching,missing.verify)
  const {ticket} = rec.begin(query,false)
  const context = {...ticket.context}
  change(rec,context)
  const result = await rec.accept(ticket,reply(ticket,bytes,context))
  assert.equal(result.status,expected)
  assert.equal(rec.read(),null)
  controls[name] = result.status
}
await control('other_block',packet(1,64),()=>{},'withheld')
await control('truncated',full.subarray(0,full.length-1),()=>{},'withheld')
await control('other_query',full,(_,ctx)=>{ctx.address=rows.at(-1)[0]},'withheld')
await control('pause',full,rec=>rec.pause(),'stale')
let pair=matching
const rec = make(()=>pair,missing.verify)
const ok = rec.begin(query,false)
assert.equal((await rec.accept(ok.ticket,reply(ok.ticket,full))).status,'verified')
checkRead(rec.read(),query,v)
pair={finalized:anchor,committed:{...anchor,revision:0}}
assert.equal(rec.read(),null)
assert.equal(rec.begin(query,false).status,'withheld')
controls.revision_drift='cleared'

console.log(JSON.stringify({
  distinct_fields:meta.reference.reduce((s,r)=>s+r.length,0), packets:outcomes,
  retry:{recovered,held,total_bytes:delta.length+full.length}, controls
}))
