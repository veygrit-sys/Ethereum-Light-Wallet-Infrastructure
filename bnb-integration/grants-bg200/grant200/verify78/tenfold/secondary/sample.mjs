import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
import {review,encode,borrowReview,decodeReview,poolBytes,dropPool,frame} from '../sdk.mjs'
const [kind,method]=process.argv.slice(2)
assert(['fixed','varied'].includes(kind))
const n=100000,cut=99000,asset='0x'+'1'.repeat(40)
const quantity=i=>kind==='fixed'?1:1+(i*43)%97
let sum=0n
const rows=Array.from({length:n},(_,i)=>{
 const u=quantity(i)
 assert(u>0&&u<=97)
 sum+=BigInt(u)
 return {chain:56,asset,agent:'a',version:'v1',recipient:'m',id:String(i),units:String(u)}
})
const p={chain:56,asset,agent:'a',version:'v1',from:0,until:100,revoked:false,limit:String(sum),single:'97',recipients:['m']}
const binary=method==='borrow'||method==='copy'
const bytes=binary?encode(p,rows):null
function verifyBytes(b){
 const f=frame(p,b,0,true)
 assert.equal(f.n,n)
 for(let i=0;i<n;i++)if(f.ids[i]!==i||f.units[i]!==quantity(i))throw Error('frame '+i)
}
if(binary)verifyBytes(bytes)
const prefix=method==='append'?review(p,rows.slice(0,cut),0):null
const tail=prefix?rows.slice(cut):null
const whole=['atAll','materialize'].includes(method)?review(p,rows,0):null
function decision(v,left,i){
 if(v.state!=='within_declared_budget'||v.action!==false||v.remaining!==String(left))throw Error('decision '+i)
}
function validateOutput(z,count){
 assert.equal(z.results.length,count)
 assert.equal(z.reserved.length,count)
 let left=sum
 for(let i=0;i<count;i++){
  left-=BigInt(quantity(i))
  decision(z.results[i],left,i)
  const r=z.reserved[i]
  if(r.id!==String(i)||r.units!==String(quantity(i))||r.chain!==56||r.asset!==asset||r.version!=='v1'||r.agent!=='a'||r.recipient!=='m')throw Error('reserved '+i)
 }
 if(count===n)assert.equal(left,0n)
}
function verifyHistory(h,count){
 assert.equal(h.action,false)
 assert.equal(h.length,count)
 const expected=(count===n&&method==='append')?'append':kind==='fixed'?'formula':'blocks'
 assert.equal(h.mode,expected)
 validateOutput(h.materialize(),count)
}
if(prefix)verifyHistory(prefix,cut)
if(whole)verifyHistory(whole,n)
const run={
 review:()=>review(p,rows,0),
 release:()=>{dropPool();return review(p,rows,0)},
 append:()=>prefix.append(tail),
 encode:()=>encode(p,rows),
 borrow:()=>borrowReview(p,bytes,0),
 copy:()=>decodeReview(p,bytes,0),
 atAll:()=>{
  const results=new Array(n)
  // 7919 is coprime to 100000. Visit every index exactly once.
  for(let j=0;j<n;j++){const i=(j*7919)%n;results[i]=whole.at(i)}
  return results
 },
 materialize:()=>whole.materialize()
}[method]
for(let i=0;i<5;i++)run()
const before=poolBytes()
const start=performance.now()
const out=run()
const ms=performance.now()-start
const peak=process.resourceUsage().maxRSS
const pool=poolBytes()
if(method==='encode')verifyBytes(out)
else if(method==='materialize')validateOutput(out,n)
else if(method==='atAll'){
 assert.equal(out.length,n)
 let left=sum
 for(let i=0;i<n;i++){left-=BigInt(quantity(i));decision(out[i],left,i)}
 assert.equal(left,0n)
}else verifyHistory(out,n)
if(prefix)verifyHistory(prefix,cut)
dropPool()
assert.equal(poolBytes(),0)
if(out.at&&out.materialize)decision(out.at(n-1),0n,n-1)
const meta=out.checkpointBytes??whole?.checkpointBytes??0
const checkpoints=kind==='fixed'||method==='encode'?0:8*(prefix?Math.ceil(cut/64)+Math.ceil((n-cut)/64):Math.ceil(n/64))
assert.equal(meta,checkpoints)
assert.equal(pool,before)
assert.equal(pool,method==='encode'?0:8*Math.ceil((prefix?cut:n)/64))
console.log([ms.toFixed(6),peak,pool,meta,bytes?.length??(method==='encode'?out.length:0)].join(','))
