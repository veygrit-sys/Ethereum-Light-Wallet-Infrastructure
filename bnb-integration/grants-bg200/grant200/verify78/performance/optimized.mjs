// Read-only, one stable JSON policy, one sequential batch. Inputs have no getters.
import {hold,simulateQueueIndexed} from '../../round1/core.mjs'
const text=x=>typeof x==='string'&&x.length>0&&x.length<=256
const tick=x=>Number.isSafeInteger(x)&&x>=0
const max=1n<<256n
function amount(x){
 if(typeof x!=='string'||x.length>78||!/^(0|[1-9][0-9]*)$/.test(x))return null
 const a=BigInt(x)
 return a<max?a:null
}
export function optimized(p,rows,now){
 let remaining=amount(p.limit)
 const single=amount(p.single)
 // Invalid policies retain all original behavior, including normalization or errors.
 if(remaining===null||single===null||![56,204].includes(p.chain)||
   ![p.agent,p.asset,p.version].every(x=>text(x)&&!x.includes('|'))||
   ![now,p.from,p.until].every(tick)||now<p.from||now>=p.until||
   p.revoked!==false||!Array.isArray(p.recipients))return simulateQueueIndexed(p,rows,now)
 const recipients=new Set(p.recipients)
 const results=[],reserved=[],seen=new Set()
 // Single-entry cache bounds memory even when every amount is distinct.
 let last=undefined,units=null
 for(const r of rows){
  if(seen.has(r.id)){results.push(hold('replay'));continue}
  // Equality with the validated policy also validates the entire request scope.
  if(r.chain!==p.chain||r.asset!==p.asset||r.agent!==p.agent||r.version!==p.version){
   results.push(hold('scope_or_expiry'));continue
  }
  if(r.units!==last){last=r.units;units=amount(last)}
  if(units===null||!text(r.id)||!text(r.recipient)||!recipients.has(r.recipient)){
   results.push(hold('policy'));continue
  }
  if(units===0n||units>single||units>remaining){results.push(hold('budget'));continue}
  remaining-=units;seen.add(r.id);reserved.push(r)
  results.push({state:'within_declared_budget',remaining:String(remaining),action:false})
 }
 return {results,reserved}
}
