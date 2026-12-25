// Read-only in-process review. Input rows and policy are borrowed stable plain JSON.
import {detailed as baseline} from '../allfit/compact.mjs'
const BLOCK=64, SAFE=Number.MAX_SAFE_INTEGER, MAX=0xffffffff
const yes=left=>({state:'within_declared_budget',remaining:String(left),action:false})
function small(s){
 if(typeof s!=='string'||s.length===0||s.length>15)return -1
 let v=s.charCodeAt(0)-48
 if(v<0||v>9||(v===0&&s.length!==1))return -1
 for(let j=1;j<s.length;j++){
  const d=s.charCodeAt(j)-48
  if(d<0||d>9)return -1
  v=10*v+d
 }
 return v
}
const safe=(a,b)=>Number.isSafeInteger(a)&&Number.isSafeInteger(b)
const scope=(p,r)=>p.chain===r.chain&&p.asset===r.asset&&p.agent===r.agent&&p.version===r.version&&r.recipient===p.recipients[0]
const after=(id,last)=>typeof id==='string'&&id.length<=256&&(id.length>last.length||(id.length===last.length&&id>last))
const inRange=(i,n)=>Number.isSafeInteger(i)&&i>=0&&i<n
// One bounded scratch buffer per isolate. Only independent copies of checkpoints escape.
let scratch=new Float64Array(0)
function lease(n){
 const slots=Math.ceil(n/BLOCK)
 if(slots>65536)return new Float64Array(slots)
 if(slots>scratch.length)scratch=new Float64Array(slots)
 return scratch
}
export function poolBytes(){return scratch.byteLength}
export function dropPool(){scratch=new Float64Array(0)}
// Full JS API: no getter or deferred result. Fast path discards all tentative
// results on failure. Original logic covers duplicate IDs and uint256.
export function detailed(p,rows,t){
 if(!Array.isArray(rows))throw TypeError('rows')
 baseline(p,[],t)
 const n=rows.length,limit=Number(p.limit),single=Number(p.single)
 if(!safe(limit,single)||p.recipients.length!==1)return baseline(p,rows,t)
 let prev='',left=limit
 const results=new Array(n)
 for(let i=0;i<n;i++){
  const r=rows[i],u=small(r.units)
  if(!scope(p,r)||!after(r.id,prev)||u<=0||u>single||u>left)return baseline(p,rows,t)
  prev=r.id
  left-=u
  results[i]=yes(left)
 }
 return {results,reserved:rows.slice()}
}
function replay(p,rows,t){
 const z=baseline(p,rows,t)
 return Object.freeze({length:rows.length,mode:'replay',action:false,checkpointBytes:0,
  at(i){return inRange(i,rows.length)?{...z.results[i]}:undefined},
  materialize(){return {results:z.results.map(x=>({...x})),reserved:z.reserved.slice()}},
  append(tail){if(!Array.isArray(tail))throw TypeError('tail');return review(p,rows.concat(tail),t)}})
}
// Scalar append may retain a bounded chain of immutable segments; any break in
// global order or budget triggers an authoritative replay in arrival order.
function batch(p,t,rows,bin,parent){
 const n=bin?bin.n:rows.length
 const source=i=>bin?{chain:p.chain,asset:p.asset,agent:p.agent,version:p.version,
   recipient:p.recipients[0],id:String(bin.ids[i]),units:String(bin.units[i])}:rows[i]
 const initial=parent?parent.left:Number(p.limit), single=Number(p.single)
 const offset=parent?parent.size:0
 function allRows(){
  const head=parent?parent.allRows():[]
  if(bin){for(let i=0;i<n;i++)head.push(source(i));return head}
  return head.concat(rows)
 }
 const fallback=()=>replay(p,allRows(),t)
 if(!safe(initial,single)||p.recipients.length!==1)return fallback()
 if(parent&&parent.depth>=32)return review(p,allRows(),t)
 let sum=0,last=parent?parent.last:'',constant=true,first=0
 const tmp=lease(n)
 if(bin){
  let prev=-1
  for(let i=0;i<n;i++){
   const id=bin.ids[i],u=bin.units[i]
   if(id<=prev||u===0||u>single||u>initial-sum)return fallback()
   if((i&63)===0)tmp[i>>>6]=sum
   if(i===0)first=u
   else if(u!==first)constant=false
   prev=id;sum+=u
  }
  if(n)last=String(prev)
 }else{
  for(let i=0;i<n;i++){
   const r=rows[i],u=small(r.units)
   if(!scope(p,r)||!after(r.id,last)||u<=0||u>single||u>initial-sum)return fallback()
   if((i&63)===0)tmp[i>>>6]=sum
   if(i===0)first=u
   else if(u!==first)constant=false
   last=r.id;sum+=u
  }
 }
 const sums=constant?null:tmp.slice(0,Math.ceil(n/BLOCK))
 const amount=i=>bin?bin.units[i]:small(rows[i].units)
 const left=initial-sum,size=offset+n
 function at(i){
  if(!inRange(i,size))return undefined
  if(i<offset)return parent.at(i)
  const j=i-offset
  if(constant)return yes(initial-(j+1)*first)
  let spent=sums[j>>>6]
  for(let k=j-j%BLOCK;k<=j;k++)spent+=amount(k)
  return yes(initial-spent)
 }
 function fill(results,reserved){
  if(parent)parent.fill(results,reserved)
  let bal=initial
  for(let i=0;i<n;i++){
   bal-=constant?first:amount(i)
   results[offset+i]=yes(bal)
   reserved[offset+i]=source(i)
  }
 }
 const link={size,left,last,at,fill,allRows,depth:(parent?.depth||0)+1,
   bytes:(parent?.bytes||0)+(sums?sums.byteLength:0)}
 return Object.freeze({length:size,mode:parent?'append':constant?'formula':'blocks',action:false,
  checkpointBytes:link.bytes,at,
  materialize(){const results=new Array(size),reserved=new Array(size);fill(results,reserved);return {results,reserved}},
  append(tail){if(!Array.isArray(tail))throw TypeError('tail');return batch(p,t,tail,null,link)}
 })
}
export function review(p,rows,t){
 if(!Array.isArray(rows))throw TypeError('rows')
 baseline(p,[],t)
 return batch(p,t,rows,null,null)
}
// BPE1, count, policy length, policy UTF-8 + zero padding, two LE u32 arrays.
// A canonical homogeneous policy is shared by the entire batch.
function meta(p){
 if(p.recipients.length!==1)throw TypeError('single recipient required')
 return new TextEncoder().encode(JSON.stringify([p.chain,p.asset,p.agent,p.version,p.recipients[0],
  p.limit,p.single,p.from,p.until,p.revoked]))
}
const magic=0x31455042
const offsetFor=m=>12+4*Math.ceil(m/4)
const little=new Uint8Array(new Uint32Array([1]).buffer)[0]===1
function num32(x){const v=small(x);if(v<0||v>MAX)throw RangeError('uint32');return v}
export function encode(p,rows){
 if(!Array.isArray(rows)||!little)throw TypeError('rows or host')
 baseline(p,[],p.from)
 const n=rows.length,m=meta(p),off=offsetFor(m.length),b=new Uint8Array(off+8*n)
 new Uint32Array(b.buffer,0,3).set([magic,n,m.length])
 b.set(m,12)
 const ids=new Uint32Array(b.buffer,off,n),units=new Uint32Array(b.buffer,off+4*n,n)
 for(let i=0;i<n;i++){
  const r=rows[i]
  if(!scope(p,r))throw TypeError('scope')
  ids[i]=num32(r.id);units[i]=num32(r.units)
 }
 return b
}
export function frame(p,bytes,t,borrow=false){
 baseline(p,[],t)
 if(!little||!(bytes instanceof Uint8Array)||bytes.byteLength<12||!(bytes.buffer instanceof ArrayBuffer))throw TypeError('bytes')
 const b=borrow?bytes:new Uint8Array(bytes)
 const view=new DataView(b.buffer,b.byteOffset,b.byteLength)
 const n=view.getUint32(4,true),m=meta(p),off=offsetFor(m.length)
 if(view.getUint32(0,true)!==magic||view.getUint32(8,true)!==m.length||b.length!==off+8*n||
   b.byteOffset%4!==0)throw TypeError('format')
 for(let i=0;i<off-12;i++)if(b[i+12]!== (m[i]??0))throw TypeError('policy mismatch')
 const start=b.byteOffset+off
 const ids=new Uint32Array(b.buffer,start,n),units=new Uint32Array(b.buffer,start+4*n,n)
 return {ids,units,n,b}
}
function read(p,bytes,t,borrow){
 return batch(p,t,null,frame(p,bytes,t,borrow),null)
}
export const decodeReview=(p,b,t)=>read(p,b,t,false)
// Opt-in zero copy. Caller owns an aligned, immutable-by-contract buffer.
export const borrowReview=(p,b,t)=>read(p,b,t,true)

// BPR1 = magic + count + n f64 remaining balances + n decision codes + BPE1.
// All balances in this protocol are exact safe integers. 0 means accepted.
// Only serialized frames emitted by this process are trusted as responses.
const reasons=['ok','replay','scope_or_expiry','policy','budget']
export function response(input){
 const {n,b}=input
 const out=new Uint8Array(8+9*n+b.length)
 new Uint32Array(out.buffer,0,2).set([0x31525042,n])
 out.set(b,8+9*n)
 return {out,balances:new Float64Array(out.buffer,8,n),codes:new Uint8Array(out.buffer,8+8*n,n)}
}
export function packed(p,bytes,t){
 const inp=frame(p,bytes,t,true), {n,ids,units}=inp
 const cap=Number(p.limit),single=Number(p.single)
 if(!safe(cap,single))throw RangeError('use decodeReview for large balances')
 const {out,balances,codes}=response(inp)
 let prev=-1,left=cap
 for(let i=0;i<n;i++){
  const id=ids[i],u=units[i]
  if(id<=prev||!u||u>single||u>left){
   const full=batch(p,t,null,inp,null).materialize().results
   left=cap
   for(let j=0;j<n;j++){
    const r=full[j]
    if(r.state==='hold'){
     const code=reasons.indexOf(r.reason)
     if(code<1)throw Error('unknown decision')
     codes[j]=code
    }else left=Number(r.remaining)
    balances[j]=left
   }
   return out
  }
  prev=id
  left-=u
  balances[i]=left
 }
 return out
}
// Display helper for locally generated packets only. Never infer authorization.
export function expand(p,out,t){
 if(!(out instanceof Uint8Array)||out.length<8||out.byteOffset%8!==0)throw TypeError('result')
 const [magic,n]=new Uint32Array(out.buffer,out.byteOffset,2)
 if(magic!==0x31525042||out.length<8+9*n)throw TypeError('header')
 const {ids,units}=frame(p,out.subarray(8+9*n),t,false)
 if(ids.length!==n)throw TypeError('size')
 const balances=new Float64Array(out.buffer,out.byteOffset+8,n)
 const results=new Array(n),reserved=[]
 for(let i=0;i<n;i++){
  const c=out[8+8*n+i]
  if(c>=reasons.length||!Number.isSafeInteger(balances[i])||balances[i]<0)throw TypeError('entry')
  if(c)results[i]={state:'hold',reason:reasons[c],action:false}
  else{
   results[i]=yes(balances[i])
   reserved.push({chain:p.chain,asset:p.asset,agent:p.agent,version:p.version,
      recipient:p.recipients[0],id:String(ids[i]),units:String(units[i])})
  }
 }
 return {results,reserved}
}
