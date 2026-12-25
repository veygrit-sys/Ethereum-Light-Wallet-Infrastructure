// Plain, stable JSON. No keys, network, or persistent side effects.
// A position counts once per original input, not once per tested API.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
for(const [path,sha] of [
 ['../allfit/compact.mjs','0368bcc236c68116c7dd43ff01785b6fad0cc6a4'],
 ['../performance/optimized.mjs','23e8da3c7af8a40729b3f2c0b04cf9c76cae9a57'],
 ['../../round1/core.mjs','b74fda5bea8e5feae76ed6cd8cb35da81f567c0f'],
 ['../../modules.mjs','68e79faed2f35eee28ed1fb310569eb981f3d933']
]){
 const bytes=readFileSync(new URL(path,import.meta.url))
 assert.equal(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'),sha,path)
}
const {detailed:prior}=await import('../allfit/compact.mjs')
const {review,detailed,encode,decodeReview,borrowReview,dropPool,poolBytes,packed,expand}=await import('./sdk.mjs')
const stats={seed:1865417,batches:0,positions:0,binaryBatches:0,binaryPositions:0,packedFrames:0,immutableAppendChecks:0,invalidPolicyChecks:0,invalidBinaryChecks:0,outcome:{accept:0,replay:0,scope_or_expiry:0,policy:0,budget:0}}
let seed=stats.seed
function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed*n/4294967296)}
const pick=list=>list[rnd(list.length)]
const max=(1n<<256n)-1n,u32='4294967295'
const base={asset:'0x'+'4'.repeat(40),chain:56,agent:'x',recipients:['m'],from:1,until:8,version:'v',revoked:false,limit:'100',single:'70'}
function row(i,v=1,patch={}){
 return {chain:56,agent:'x',asset:base.asset,version:'v',recipient:'m',id:String(i),units:String(v),...patch}
}
function freezeRows(rows){for(const r of rows)Object.freeze(r);return Object.freeze(rows)}
// The reference only tracks exact admitted IDs and total BigInt exposure.
// String round-trip avoids copying the SDK's decimal grammar.
const validText=v=>typeof v==='string'&&v.length>=1&&v.length<=256
function oracle(p,rows){
 let spent=0n
 const ids=new Map(), reserved=[], results=[]
 for(const r of rows){
  let reason,n
  if(ids.has(r.id))reason='replay'
  else if(!['asset','version','chain','agent'].every(k=>p[k]===r[k]))reason='scope_or_expiry'
  else{
   try{if(typeof r.units==='string')n=BigInt(r.units)}catch{}
   if(n===undefined||n<0n||n>max||String(n)!==r.units||!validText(r.id)||!validText(r.recipient)||!p.recipients.includes(r.recipient))reason='policy'
   else if(!n||n>BigInt(p.single)||spent+n>BigInt(p.limit))reason='budget'
  }
  if(reason)results.push({state:'hold',reason,action:false})
  else{
   spent+=n; ids.set(r.id,true); reserved.push(r)
   results.push({state:'within_declared_budget',remaining:String(BigInt(p.limit)-spent),action:false})
  }
  stats.outcome[reason||'accept']++
 }
 return {results,reserved}
}
function verifyHistory(h,ref){
 assert.equal(h.length,ref.results.length)
 assert.equal(h.action,false)
 for(const i of [-1,0.25,NaN,h.length,h.length+1])assert.equal(h.at(i),undefined)
 // Exercise random access out of order, before and after full expansion.
 for(let i=ref.results.length-1;i>=0;i--)assert.deepEqual(h.at(i),ref.results[i])
 assert.deepEqual(h.materialize(),ref)
 if(ref.results.length)assert.deepEqual(h.at(0),ref.results[0])
}
function check(rows,patch={},binary=false,t=1){
 const p=Object.freeze({...base,...patch})
 Object.freeze(p.recipients);freezeRows(rows)
 const ref=oracle(p,rows)
 assert.deepEqual(prior(p,rows,t),ref)
 assert.deepEqual(detailed(p,rows,t),ref)
 const h=review(p,rows,t)
 verifyHistory(h,ref)
 if(rows.length<3000){
  const cut=rows.length>>1
  const head=freezeRows(rows.slice(0,cut))
  const before=review(p,head,t),old=prior(p,head,t)
  const extended=before.append(freezeRows(rows.slice(cut)))
  verifyHistory(extended,ref)
  verifyHistory(before,old)
  const extra=freezeRows([row(0),row('x',11),row('x',8)])
  verifyHistory(extended.append(extra),prior(p,rows.concat(extra),t))
  verifyHistory(extended,ref)
  verifyHistory(h,ref)
  stats.immutableAppendChecks+=2
 }
 if(binary){
  const b=encode(p,rows)
  assert(b instanceof Uint8Array)
  if(Number.isSafeInteger(Number(p.limit))&&Number.isSafeInteger(Number(p.single))){
   const packet=packed(p,b,t)
   assert.deepEqual(expand(p,packet,t),ref)
   const values=new Float64Array(packet.buffer,8,rows.length)
   let balance=Number(p.limit)
   for(let i=0;i<rows.length;i++){
    if(ref.results[i].state==='within_declared_budget')balance=Number(ref.results[i].remaining)
    assert.equal(values[i],balance)
   }
   stats.packedFrames++
  }else assert.throws(()=>packed(p,b,t),RangeError)
  const before=Array.from(b)
  const owned=decodeReview(p,b,t),borrowed=borrowReview(p,b,t)
  verifyHistory(borrowed,ref)
  if(rows.length&&rows.length<3000){
   const tail=freezeRows([rows[0],row(99)])
   verifyHistory(borrowed.append(tail),prior(p,rows.concat(tail),t))
   verifyHistory(borrowed,ref)
   stats.immutableAppendChecks++
  }
  assert.deepEqual(Array.from(b),before)
  b.fill(0) // Release borrowed view first. Owned view must remain stable.
  verifyHistory(owned,ref)
  stats.binaryBatches++;stats.binaryPositions+=rows.length
 }
 stats.batches++;stats.positions+=rows.length
}
check([],{},true)
check([row(0,60),row(0,61,{chain:204}),row(1,41),row(1,40),row(2)])
check([row(0,0),row(0,1),row(0,30),row(u32,u32),row(2,75),row(3,24)],{limit:'4294967320',single:u32},true,7)
check([row(1,60),row(2,41),row(2,40),row(2,1)],{},true)
check([row(1,1),row(2,2),row(3,3)],{limit:'0'},true)
check([row(1),row(1),row(2)],{single:'0'},true)
check([row('a'),row('b',1,{recipient:'other'}),row('b',1,{recipient:'m'})],{recipients:['other','m']})
const ids=['0','00','01','123','1',' 1','١','𠮷','é','e\u0301','a\0','__proto__','😀','x'.repeat(256),'','','x'.repeat(257),null,false,1,{}]
check(ids.concat([...ids].reverse()).map(id=>row(0,1,{id})))
for(const k of ['agent','asset','chain','id','recipient','version','units']){
 const bad=row('a');delete bad[k];check([bad,row('a')])
}
const invalid=['','01','-0','0x1','1\n','+1','1e0',' 1','-1','1.0',null,{},[],true,1,'٠',String(max+1n)]
check(invalid.map((units,i)=>row(i,1,{units})))
for(const v of [(1n<<32n)-1n,1n<<32n,10n**15n,2n**53n-1n,2n**53n,2n**53n+1n,2n**128n,max]){
 const policy={single:String(v),limit:String(v)}
 check([row(1,v-1n),row(2,2),row(3),row(2),row(3)],policy)
 check([row(1,v),row(2,1)],policy)
 check([row(0,v+1n),row(1,1)],policy)
}
for(const count of [64,128,256,512,1024])for(const size of [count-1,count,count+1]){
 const rows=Array.from({length:size},(_,i)=>row(11*i+5,1+43*i%97))
 const exact=rows.reduce((s,x)=>s+BigInt(x.units),0n)
 check(rows,{single:'97',limit:String(exact)},true)
 check([...rows].reverse(),{single:'97',limit:String(exact-1n)},true)
 check([...rows,row(5,13),row(65520,1)],{single:'97',limit:String(exact+1n)},true)
 check(rows.map((x,i)=>row(i,3)),{single:'3',limit:String(3*size-1)},true)
}
for(let j=0;j<96;j++){
 const chain=pick([56,204])
 const binary=j%3===0
 const rows=Array.from({length:64+rnd(65)},(_,i)=>{
  const r=row(rnd(95),rnd(111),{chain})
  if(binary)return r
  if(rnd(4)===0)r.id=pick(ids)
  if(rnd(6)===0)r.units=pick(invalid)
  if(rnd(5)===0)r[pick(['agent','chain','recipient','asset','version'])]='different'
  return r
 })
 check(rows,{chain,limit:pick(['0','64','1780','6200']),single:pick(['48','97','110'])},binary,1+rnd(7))
}
for(const variable of [false,true]){
 const items=Array.from({length:100000},(_,i)=>row(i,variable?1+i*43%97:1))
 check(items,{single:'97',limit:String(items.reduce((s,r)=>s+Number(r.units),0))},true)
}
for(const [patch,t=1] of [[{revoked:true}],[{chain:1}],[{limit:'00'}],[{single:String(max+1n)}],[{from:-1}],[{asset:'a|b'}],[{recipients:null}],[{},0],[{},8],[{},1.5]]){
 const p={...base,...patch}
 for(const fn of [review,detailed]){
  assert.throws(()=>fn(p,[row(1)],t))
  stats.invalidPolicyChecks++
 }
}
for(const r of [row('01'),row('x'),row(1,'-1'),row(1,'01'),row(4294967296),row(1,4294967296),row(0,1,{agent:'x2'}),row(0,1,{recipient:'other'})]){
 assert.throws(()=>encode(base,[r]));stats.invalidBinaryChecks++
}
const frame=encode(base,[row(2),row(1)])
for(const b of [frame.subarray(0,frame.length-1),frame.subarray(0,1)]){
 assert.throws(()=>decodeReview(base,b,1));stats.invalidBinaryChecks++
}
for(const offset of [0,4,8,12,16]){
 const b=frame.slice();b[offset]^=1
 assert.throws(()=>decodeReview(base,b,1));stats.invalidBinaryChecks++
}
for(const patch of [{chain:204},{limit:'101'},{single:'69'},{until:9},{recipients:['n']}]){
 assert.throws(()=>decodeReview({...base,...patch},frame,1));stats.invalidBinaryChecks++
}
const unaligned=new Uint8Array(frame.length+1).subarray(1)
unaligned.set(frame)
assert.throws(()=>borrowReview(base,unaligned,1));stats.invalidBinaryChecks++
verifyHistory(decodeReview(base,unaligned,1),prior(base,[row(2),row(1)],1))
const seq=Array.from({length:80},(_,i)=>row(i,1+i%2))
const wide={...base,limit:'150'}
let h=review(wide,[],1)
for(let i=0;i<seq.length;i++){
 const prev=h
 h=prev.append([seq[i]])
 verifyHistory(prev,prior(wide,seq.slice(0,i),1))
 verifyHistory(h,prior(wide,seq.slice(0,i+1),1))
 stats.immutableAppendChecks++
}
verifyHistory(h.append([seq[0]]),prior(wide,seq.concat(seq[0]),1))
const blocks=review(wide,seq,1)
assert.equal(blocks.mode,'blocks')
assert.equal(blocks.checkpointBytes,16)
assert.equal(review(base,[row(0),row(1)],1).mode,'formula')
assert(poolBytes()<=524288)
dropPool()
assert.equal(poolBytes(),0)
verifyHistory(blocks,prior(wide,seq,1))
assert(Object.values(stats.outcome).every(n=>n>0))
console.log(JSON.stringify({...stats,mismatches:0}))
