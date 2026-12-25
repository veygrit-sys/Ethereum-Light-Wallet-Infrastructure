import {createHash} from 'node:crypto'
import {budgetReview,inferenceReview,assetReview,factReview} from '../modules.mjs'
const ts=x=>Number.isSafeInteger(x)&&x>=0
const id=x=>typeof x==='string'&&x.length>0&&x.length<=256
const uint=x=>typeof x==='string'&&/^(0|[1-9][0-9]{0,77})$/.test(x)&&BigInt(x)<2n**256n
export const hold=reason=>({state:'hold',reason,action:false})
// Canonical JSON subset, no undefined/floats/prototype keys and no arbitrary JS objects.
export function canonical(x){
 if(x===null||typeof x==='boolean'||typeof x==='string'||Number.isSafeInteger(x))return JSON.stringify(x)
 if(Array.isArray(x))return '['+x.map(canonical).join(',')+']'
 if(!x||Object.getPrototypeOf(x)!==Object.prototype)throw Error('type')
 return '{'+Object.keys(x).sort().map(k=>{if(['__proto__','constructor','prototype'].includes(k))throw Error('key');return JSON.stringify(k)+':'+canonical(x[k])}).join(',')+'}'
}
export const digest=x=>createHash('sha256').update(canonical(x)).digest('hex')
export function preflight(p,r,res,now,approval,usedIds=[]){
 try{
  if(!approval||!ts(now)||!ts(approval.until)||now>=approval.until||approval.revoked!==false||approval.requestDigest!==digest(r)||usedIds.includes(r.id))return hold('authorization_binding')
  return budgetReview(p,r,res,now)
 }catch{return hold('invalid')}
}
// Pure sequential simulation, returns candidate reasons only. Not concurrency control.
export function simulateQueue(p,requests,now){
 const seen=[],results=[]
 for(const r of requests){
  const decision=budgetReview(p,r,seen,now)
  if(decision.state==='within_declared_budget')seen.push(r)
  results.push(decision)
 }
 return {results,reserved:seen}
}
export function assignEvidence(rows){
 const used=new Map(),bad=new Set()
 for(const r of rows){
  if(!r||!id(r.key)||!id(r.invoice))return hold('invalid')
  if(used.has(r.key)&&used.get(r.key)!==r.invoice)bad.add(r.key)
  else used.set(r.key,r.invoice)
 }
 return {state:bad.size?'hold':'observed',unique:used.size,conflicts:bad.size,action:false}
}
export function lifecycle({received,canceled,disputed,now,until,ruleVersion}){
 if(![received,canceled,disputed].every(x=>typeof x==='boolean')||!ts(now)||!ts(until)||!id(ruleVersion))return hold('invalid')
 return {state:canceled||disputed||!received||now>=until?'hold':'review_candidate',reason:canceled?'canceled':disputed?'disputed':!received?'missing_receipt':now>=until?'deadline':'observed',ruleVersion,action:false}
}
export function amountSummary(rows){
 const seen=new Set(),s={}
 for(const r of rows){
  if(!r||!id(r.key)||!id(r.asset)||!uint(r.units)||!['observed','pending','removed','fee','refund'].includes(r.state))return hold('invalid')
  if(seen.has(r.key))return hold('duplicate')
  seen.add(r.key)
  if(!Object.hasOwn(s,r.asset)){if(['__proto__','constructor','prototype'].includes(r.asset))return hold('asset');s[r.asset]={observed:0n,pending:0n,removed:0n,fee:0n,refund:0n}}
  s[r.asset][r.state]+=BigInt(r.units)
 }
 return Object.fromEntries(Object.entries(s).map(([k,v])=>[k,Object.fromEntries(Object.entries(v).map(([a,b])=>[a,String(b)]))]))
}
export function model(x){if(!Number.isSafeInteger(x)||x<0||x>255)throw Error('range');return Math.floor((3*x+2)/4)}
export function publicDiagnostic(ok){return {code:ok===true?'ok':'hold',action:false}}
export function metadata(e,p,now,allowed,usedNonces){
 if(!p||!Array.isArray(allowed)||!allowed.includes(p.verifierVersion)||!Array.isArray(usedNonces)||usedNonces.includes(p.nonce))return hold('verifier_or_replay')
 return inferenceReview(e,p,now)
}
export function project(r,fields){
 if(!r||!Array.isArray(fields)||fields.some(k=>!id(k)||['__proto__','constructor','prototype'].includes(k)))throw Error('field')
 return Object.fromEntries(fields.filter(k=>Object.hasOwn(r,k)).map(k=>[k,r[k]]))
}
export function fresh(record,now,maxAge){return ts(record)&&ts(now)&&ts(maxAge)&&record<=now&&now-record<=maxAge}
export function visible(rows,cutoff){
 if(!ts(cutoff))throw Error('cutoff')
 const out=[]
 for(const r of rows){
  if(!ts(r.known)||!ts(r.effective)||r.effective>r.known||!id(r.key))throw Error('record')
  if(r.known<=cutoff&&r.effective<=cutoff)out.push(r)
 }
 return out
}
export function latest(rows,cutoff){
 const m=new Map()
 for(const r of visible(rows,cutoff)){
  const d=digest(r),old=m.get(r.key)
  if(!old||r.known>old.r.known)m.set(r.key,{r,d,conflict:false})
  else if(r.known===old.r.known&&d!==old.d)old.conflict=true
 }
 if([...m.values()].some(x=>x.conflict))return hold('conflict')
 return [...m.values()].map(x=>x.r).sort((a,b)=>a.key<b.key?-1:a.key>b.key?1:0)
}
export function seal(rows){
 const out=[];let prev='genesis'
 for(const r of rows){
  const data={seq:out.length,prev,record:r},hash=digest(data)
  out.push({...data,hash});prev=hash
 }
 return out
}
// Integrity relative to the supplied tip only; no external trust, disk atomicity or truncation guarantee.
export function replay(rows,expectedTip,expectedCount){
 if(!Array.isArray(rows)||rows.length!==expectedCount)return hold('missing')
 let prev='genesis'
 try{for(let i=0;i<rows.length;i++){const {seq,record,hash,prev:link}=rows[i];if(seq!==i||link!==prev||hash!==digest({seq,prev:link,record}))return hold('broken');prev=hash}
 if(prev!==expectedTip)return hold('tip')
 return {state:'integrity_match',records:rows.map(r=>r.record),action:false}
 }catch{return hold('invalid')}
}
export function coverage(times,start,end){
 if(!ts(start)||!ts(end)||start>end||end-start>1e6)throw Error('window')
 const a=new Set(times.filter(t=>ts(t)&&t>=start&&t<end))
 return {observed:a.size,missing:end-start-a.size}
}
export function sourceRoots(rows){
 // Input roots are caller-declared top-level affiliations, unknowns excluded.
 if(!Array.isArray(rows))return hold('invalid')
 const roots=new Set()
 for(const r of rows){if(!r||!id(r.root))return hold('unknown_root');roots.add(r.root)}
 return {state:'declared_groups',count:roots.size,action:false}
}
export function decisionPacket({agent,inference,asset,fact,now}){
 try{
  const a=preflight(agent.policy,agent.request,agent.reservations,now,agent.approval,agent.usedIds)
  const b=metadata(inference.expected,inference.evidence,now,inference.allowed,inference.usedNonces)
  const c=assetReview(asset.scope,asset.record,now)
  const d=factReview(fact.records,fact.claim,now)
  return {state:[a,b,c,d].some(x=>x.state==='hold')?'hold':'review_candidate',agent:a,inference:b,asset:c,fact:d,action:false}
 }catch{return hold('invalid_packet')}
}
// Single-scope snapshot optimization. This is equivalent to simulateQueue for
// valid requests under one fixed policy and positive amounts; no external lock.
export function simulateQueueIndexed(p,requests,now){
 let remaining=BigInt(p.limit);const seen=new Set(),reserved=[],results=[]
 for(const r of requests){
  let decision=seen.has(r.id)?hold('replay'):budgetReview({...p,limit:String(remaining)},r,[],now)
  if(decision.state==='within_declared_budget'){remaining=BigInt(decision.remaining);seen.add(r.id);reserved.push(r)}
  results.push(decision)
 }
 return {results,reserved}
}
// Caller supplies the pinned grant150 review function; it decodes requested observations.
// Absence or inconclusive receipt never changes a candidate into settlement.
export function withReceipt(packet,request,review){
 if(typeof review!=='function')return hold('receipt_adapter_missing')
 try{
  const cross=decisionPacket(packet),receipt=review(request)
  if(receipt.state!=='rpc_observed'||receipt.settlement!==false||receipt.verified!==false||!Array.isArray(receipt.classified)||!receipt.classified.some(x=>x.state==='candidate')||cross.state!=='review_candidate')
   return hold('receipt_or_review_incomplete')
  // Deliberately do not bind different business objects merely because both reports pass.
  // Caller still needs an authenticated relation between agent request and invoice.
  return {state:'separate_observations',receipt,cross,attributionVerified:false,action:false}
 }catch{return hold('invalid_receipt')}
}
