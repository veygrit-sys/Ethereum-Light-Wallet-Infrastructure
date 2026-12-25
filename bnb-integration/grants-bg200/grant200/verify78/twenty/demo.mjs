// Offline CLI demonstration of the public API. All entries are synthetic.
import {reviewBytes} from './index.mjs'
import assert from 'node:assert/strict'
const common={chain:56,asset:'0x'+'1'.repeat(40),agent:'a',version:'v1'}
const unit=10n**60n+1n
const p={...common,from:0,until:100,revoked:false,limit:String(5n*unit),
         single:String(8n*unit),recipients:['service','data']}
const requests=[
 ['inv-120','service',7],['inv-98','data',4],['inv-98','data',1],
 ['inv-41','invalid',1],['inv-120','service',1]
]
const rows=requests.map(([id,recipient,n])=>({...common,recipient,id,units:String(unit*BigInt(n))}))
const out=reviewBytes(Buffer.from(JSON.stringify({p,rows})))
const {results,reserved}=JSON.parse(out.bytes)
assert.equal(out.path,'native')
assert.deepEqual(results.map(x=>x.reason||x.remaining),['budget',String(unit),'replay','policy','0'])
assert.deepEqual(reserved.map(r=>r.id),['inv-98','inv-120'])
assert(results.every(r=>r.action===false))
console.log(JSON.stringify({results,accepted:reserved.map(r=>r.id)},null,2))
