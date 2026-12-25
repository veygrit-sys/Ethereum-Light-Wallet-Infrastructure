import {lifecycle,hold,preflight,digest} from '../../round1/core.mjs'
import {budgetReview} from '../../modules.mjs'

// Inputs are synthetic, normalized policy and observation records.
export function delegate(p,r,approval,t,revokedAt){
 return preflight({...p,revoked:p.revoked||t>=revokedAt},r,[],t,approval)
}
export function windowReview(p,req,rows,t){
 const day=Math.floor(t/86400)
 const pending=rows.filter(x=>x.created<=t && (x.closed==null||x.closed>t))
 return budgetReview({...p,from:day*86400,until:(day+1)*86400},req,pending,t)
}
export function receiptReview(events,now,version){
 const ev=events.filter(x=>x.at<=now)
 const first=ev.find(x=>x.type==='receipt')
 const cancel=ev.find(x=>x.type==='cancel')
 if(cancel&&first&&cancel.at===first.at&&(cancel.seq==null||first.seq==null||cancel.seq===first.seq))return hold('unordered')
 return lifecycle({received:!!first,canceled:!!cancel,disputed:false,ruleVersion:version,now,until:10})
}
// Model the exact, read-only JSON-RPC tools/call subset as a second route.
export function rpc(msg){
 const q=JSON.parse(msg)
 if(q.jsonrpc!=='2.0'||q.method!=='tools/call'||q.params?.name!=='review')throw Error('unknown operation')
 const {events,now,version}=q.params.arguments
 const {state,reason}=receiptReview(events,now,version)
 return JSON.stringify({jsonrpc:'2.0',id:q.id,result:{content:[{type:'text',text:JSON.stringify({state,reason,version,action:false})}]}})
}
export function escrow(job){
 if(job.state!=='Submitted'||!job.actor||job.actor!==job.evaluator)return hold('authority')
 return lifecycle({received:job.arrival<=job.now,canceled:false,disputed:job.disputed,now:job.now,until:job.expiry,ruleVersion:'8183-local'})
}
export function exposure(entries){
 const rates=new Map()
 for(const {id,status,units} of entries){
  if(!['quote','reserved','posted','failureFee'].includes(status)||!/^\d+$/.test(units))throw Error('category')
  if(rates.has(id))throw Error('only independent line items')
  rates.set(id,{status,n:BigInt(units)})
 }
 let booked=0n,uncertain=0n
 for(const {status,n} of rates.values()){
  if(status==='posted'||status==='failureFee')booked+=n
  else uncertain+=n
 }
 return {booked,upper:booked+uncertain}
}
export function observations(responses){
 const first=new Map()
 for(const {invoice,body} of responses){
  const d=digest(body)
  if(first.has(invoice)&&first.get(invoice)!==d)return hold('conflict')
  first.set(invoice,d)
 }
 return {count:first.size,action:false}
}
