import assert from 'node:assert/strict'
import {reserveBatch,classify} from './sdk.js'
let seed=12345, total=0
function next(){return seed=(Math.imul(seed,1664525)+1013904223)>>>0}
for(let t=0;t<500;t++){
 const limit=t%2?next():1000
 const rows=Array.from({length:next()%400},()=>({asset:'x',units:String(t%3?next()%101:next())}))
 let left=BigInt(limit)
 const flags=rows.map(r=>{const a=BigInt(r.units);if(a>left)return 0;left-=a;return 1})
 for(const engine of ['ts','wasm'])assert.deepEqual([...reserveBatch('x',String(limit),rows,engine)],flags)
 total+=rows.length
}
for(const engine of ['ts','wasm']){
 for(const units of ['','01','-2','0x01','4294967296','2.5',2,null])assert.throws(()=>reserveBatch('x','3',[{asset:'x',units}],engine))
 assert.throws(()=>reserveBatch('x','1',[{asset:'y',units:'1'}],engine))
 assert.throws(()=>classify(new Uint32Array(1),-1,engine))
 const a=classify(new Uint32Array([4294967295,1,0]),4294967295,engine)
 assert.deepEqual([...a],[1,0,1])
 const b=classify(new Uint32Array(1000000).fill(1),500000,engine)
 assert.equal(b.reduce((x,y)=>x+y,0),500000)
 assert.deepEqual([...a],[1,0,1])
}
console.log('500 batches,',total,'random rows, boundary checks and 1M mixed rows per engine passed')
