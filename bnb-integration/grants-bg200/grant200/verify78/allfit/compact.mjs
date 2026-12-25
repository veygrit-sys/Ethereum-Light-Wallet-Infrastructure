// Pure review of a single, normalized JSON batch. No external effects.
// Never use Number beyond the exact range. For long strings use the pinned legacy parser.
import {optimized} from '../performance/optimized.mjs'
const MAX=(1n<<256n)-1n, SAFE=BigInt(Number.MAX_SAFE_INTEGER)
const text=v=>typeof v==='string' && v.length>0 && v.length<=256
const stamp=n=>Number.isSafeInteger(n)&&n>=0
const uint=s=>typeof s==='string'&&s.length<=78&&/^(0|[1-9][0-9]*)$/.test(s)&&BigInt(s)<=MAX
function validate(p,rows,t){
 if(!p||!Array.isArray(rows)||!uint(p.limit)||!uint(p.single)||![56,204].includes(p.chain)||
  ![p.agent,p.asset,p.version].every(k=>text(k)&&!k.includes('|'))||
  ![t,p.from,p.until].every(stamp)||t<p.from||t>=p.until||p.revoked!==false||
  !Array.isArray(p.recipients)||!p.recipients.every(text))throw TypeError('invalid policy or clock')
}
// Decimal strings with at most 15 digits are safe; noncanonical strings return -1.
function short(s){
 if(typeof s!=='string'||s.length===0||s.length>15)return -1
 let v=s.charCodeAt(0)-48
 if(v<0||v>9||(v===0&&s.length!==1))return -1
 for(let i=1;i<s.length;i++){
  const digit=s.charCodeAt(i)-48
  if(digit<0||digit>9)return -1
  v=10*v+digit
 }
 return v
}
const reason=['ok','replay','scope_or_expiry','policy','budget']
function run(p,rows,t,full){
 validate(p,rows,t)
 const n=rows.length,limit=BigInt(p.limit),one=BigInt(p.single)
 const verdicts=full?null:new Uint8Array(n),reasons=full?null:new Uint8Array(n)
 if(limit>SAFE||one>SAFE){
  const prior=optimized(p,rows,t)
  if(full)return prior
  let remaining=p.limit
  for(let i=0;i<n;i++){
   const r=prior.results[i]
   if(r.state==='within_declared_budget'){verdicts[i]=1;remaining=r.remaining}
   else {const k=reason.indexOf(r.reason);if(k<1)throw Error('unexpected result');reasons[i]=k}
  }
  return {verdicts,reasons,remaining,action:false}
 }
 let left=Number(limit)
 const single=Number(one), allow=p.recipients.length===1?null:new Set(p.recipients)
 const hits=new Uint8Array(Math.min(n,1048576)), ids=new Set()
 const results=full?new Array(n):null,reserved=full?new Array(n):null
 let count=0
 for(let i=0;i<n;i++){
  const r=rows[i],id=r.id
  const k=short(id),dense=k>=0&&k<hits.length
  let code=0
  if(dense?hits[k]:ids.has(id))code=1
  else if(r.chain!==p.chain||r.asset!==p.asset||r.agent!==p.agent||r.version!==p.version)code=2
  else if(!text(id)||!text(r.recipient)||!(allow?allow.has(r.recipient):p.recipients[0]===r.recipient))code=3
  else{
   let u=short(r.units)
   if(u===-1&&uint(r.units)){
    const large=BigInt(r.units)
    if(large>SAFE)code=4
    else u=Number(large)
   }
   if(!code){
    if(u<0)code=3
    else if(u===0||u>single||u>left)code=4
    else{
     if(dense)hits[k]=1
     else ids.add(id)
     left-=u
    }
   }
  }
  if(full){
   if(code)results[i]={state:'hold',reason:reason[code],action:false}
   else{
    reserved[count++]=r
    results[i]={state:'within_declared_budget',remaining:String(left),action:false}
   }
  }else{
   reasons[i]=code
   verdicts[i]=code===0?1:0
  }
 }
 if(full){reserved.length=count;return {results,reserved}}
 return {verdicts,reasons,remaining:String(left),action:false}
}
// A strict order on (UTF-16 length, UTF-16 code units) implies unique IDs.
// No order is required from clients. On any deviation, discard the speculative
// batch and use the general path. No state escapes during evaluation.
function ordered(p,rows,t,full) {
 validate(p,rows,t)
 const n=rows.length,cap=BigInt(p.limit),ceiling=BigInt(p.single)
 if(cap>SAFE||ceiling>SAFE||p.recipients.length!==1)return run(p,rows,t,full)
 const single=Number(ceiling), recipient=p.recipients[0]
 let left=Number(cap),prev=''
 const results=full?new Array(n):null
 for(let i=0;i<n;i++){
  const r=rows[i],key=r.id
  if(r.chain!==p.chain||r.asset!==p.asset||r.agent!==p.agent||r.version!==p.version||
     r.recipient!==recipient||typeof key!=='string'||key.length>256||
     key.length<prev.length||(key.length===prev.length&&key<=prev))
   return run(p,rows,t,full)
  const u=short(r.units)
  if(u<=0||u>single||u>left)return run(p,rows,t,full)
  prev=key
  left-=u
  if(full)results[i]={state:'within_declared_budget',remaining:String(left),action:false}
 }
 if(full)return {results,reserved:rows.slice()}
 return {verdicts:new Uint8Array(n).fill(1),reasons:new Uint8Array(n),remaining:String(left),action:false}
}
export function compact(p,rows,t){return ordered(p,rows,t,false)}
export function detailed(p,rows,t){return ordered(p,rows,t,true)}
