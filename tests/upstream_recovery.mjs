import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'
const {createRecovery} = await import(pathToFileURL(process.argv[2]).href)
const ctx = {chainId:1,blockNumber:1,blockHash:'0x'+'11'.repeat(32),stateRoot:'0x'+'22'.repeat(32),scheme:'test',revision:1}
const query = {address:'0x'+'33'.repeat(20),slot:null}
let trust = {finalized:ctx,committed:ctx}
const r = createRecovery({chainId:1,readTrust:()=>trust,verifiers:new Map([['test',async(c,p)=>p[0]===1?{ok:true,value:0n}:p[0]===2?{ok:true,value:null}:{ok:false}]])})
const response = (t,p,c=t.context)=>({context:c,proof:new Uint8Array([p])})
let cases = 0
let a = r.begin(query)
assert.equal(a.status,'cache')
assert.equal((await r.accept(a.ticket,response(a.ticket,1))).status,'verified')
assert.equal(r.read().value,0n); cases++
a = r.begin(query)
const b = await r.accept(a.ticket,response(a.ticket,0))
assert.equal(b.status,'fetch'); assert.equal(r.read(),null)
assert.equal((await r.accept(b.ticket,response(b.ticket,0))).status,'withheld'); cases++
a = r.begin(query,false)
assert.equal((await r.accept(a.ticket,response(a.ticket,2))).status,'verified')
assert.equal(r.read().value,null); cases++
a = r.begin(query); r.pause()
assert.equal((await r.accept(a.ticket,response(a.ticket,1))).status,'stale')
assert.equal(r.read(),null); cases++
a = r.begin(query,false)
assert.equal((await r.accept(a.ticket,response(a.ticket,1,{...a.ticket.context,stateRoot:'0x'+'44'.repeat(32)}))).status,'withheld'); cases++
trust = {finalized:ctx,committed:{...ctx,revision:0}}
assert.equal(r.begin(query).status,'withheld'); assert.equal(r.read(),null); cases++
console.log(cases)
