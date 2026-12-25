import assert from 'node:assert/strict'
import {encode,packed,expand,detailed} from '../sdk.mjs'
import {allocate,packedInto} from './slab.mjs'
const p={chain:56,agent:'a',asset:'0x'+'1'.repeat(40),version:'v1',recipients:['m'],from:1,until:8,revoked:false,limit:'100',single:'97'}
const row=(id,u=1)=>({chain:56,asset:p.asset,agent:'a',version:'v1',recipient:'m',id:String(id),units:String(u)})
let batches=0,positions=0,rejected=0
function check(rows,patch={}){
 const policy={...p,...patch}
 const b=encode(policy,rows),orig=b.slice(),out=allocate(rows.length,b.length)
 const expected=packed(policy,b,1)
 for(const fill of [0x00,0xff]){
  out.fill(fill)
  assert.equal(packedInto(policy,b,1,out),out)
  assert.deepEqual(out,expected)
  assert.deepEqual(b,orig)
  assert.deepEqual(expand(policy,out,1),detailed(policy,rows,1))
 }
 batches++;positions+=rows.length
}
const u32=4294967295
for(const n of [0,1,2,7,8,63,64,65,127,128,129,1000,10000]){
 const rows=Array.from({length:n},(_,i)=>row(i,1+(43*i)%97))
 const total=rows.reduce((s,r)=>s+Number(r.units),0)
 check(rows,{limit:String(total)})
 if(!n)continue
 check(rows,{limit:String(total-1)})
 check([...rows].reverse())
 for(const last of [row(0),row(n-1,0),row(n-1,98),row(n-1,u32),row(u32)]){
  check([...rows.slice(0,-1),last],{limit:String(total+50)})
 }
}
for(const cap of ['0','1','4294967295','9007199254740991']){
 check([row(0,0),row(0,u32),row(1,u32)],{limit:cap,single:cap})
 check([row(0,u32),row(1,1)],{limit:cap,single:cap})
}
const b=encode(p,[row(0)]),out=allocate(1,b.length)
const n=out.length
function invalid(f){assert.throws(f);rejected++}
for(const bad of [null,[],Buffer.alloc(n),out.subarray(0,n-1),new Uint8Array(n+1),
 new Uint8Array(n+8).subarray(8),new Uint8Array(new SharedArrayBuffer(n)),
 new Uint8Array(new ArrayBuffer(n,{maxByteLength:n+1}))]){
 invalid(()=>packedInto(p,b,1,bad))
}
out.set(b)
const original=out.slice()
invalid(()=>packedInto(p,out.subarray(0,b.length),1,out))
invalid(()=>packedInto(p,b,8,out))
invalid(()=>packedInto({...p,limit:'99'},b,1,out))
invalid(()=>packedInto(p,b.subarray(0,b.length-1),1,out))
const wide={...p,limit:'9007199254740992'}
invalid(()=>packedInto(wide,encode(wide,[row(0)]),1,out))
assert.deepEqual(out,original)
console.log(JSON.stringify({batches,positions,rejected,mismatches:0}))
