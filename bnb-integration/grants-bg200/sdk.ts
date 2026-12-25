// Offline reconciliation of normalized observations. No settlement authority.
export type Bill={id:string,chain:number,token:string,to:string,amount:bigint}
export type Observation=Bill & {tx:string,log:number,status:'pending'|'observed'|'removed'}
const addr=(s:string)=>typeof s==='string' && /^0x[0-9a-fA-F]{40}$/.test(s)
function valid(b:Bill){
 return typeof b.id==='string' && !!b.id && [56,204].includes(b.chain) && addr(b.token)&&addr(b.to)&&typeof b.amount==='bigint'&& b.amount>0n && b.amount<2n**256n
}
export function ledger(bills:Bill[],mode:'map'|'sorted'='map'){
 const index=new Map<string,Bill>()
 for(const b of bills){
  if(!valid(b)||index.has(b.id))throw Error('invalid or duplicate invoice')
  index.set(b.id,{...b})
 }
 const rows=mode==='sorted'?[...index.values()].sort((a,b)=>a.id<b.id?-1:1):[]
 if(mode==='sorted') index.clear()
 function find(id:string){
  if(mode==='map')return index.get(id)
  let lo=0,hi=rows.length
  while(lo<hi){const m=Math.floor((lo+hi)/2); if(rows[m].id<id)lo=m+1;else hi=m}
  return rows[lo]?.id===id?rows[lo]:undefined
 }
 const seen=new Map<string,string>(), allocated=new Set<string>(),hold=new Set<string>()
 return (e:Observation)=>{
  if(!valid(e)||typeof e.tx!=='string'||!/^0x[0-9a-fA-F]{64}$/.test(e.tx)||!Number.isSafeInteger(e.log)||e.log<0)return 'invalid'
  const k=e.chain+':'+e.tx.toLowerCase()+':'+e.log
  if(e.status==='removed'){hold.add(k);return 'review'}
  if(hold.has(k))return 'review'
  const b=find(e.id)
  if(!b)return 'unknown'
  if(b.chain!==e.chain||b.token.toLowerCase()!==e.token.toLowerCase()||b.to.toLowerCase()!==e.to.toLowerCase())return 'mismatch'
  if(e.status!=='observed')return 'pending'
  if(e.amount!==b.amount)return e.amount<b.amount?'under':'over'
  if(seen.has(k))return seen.get(k)===e.id?'duplicate':'conflict'
  if(allocated.has(e.id))return 'review'
  seen.set(k,e.id); allocated.add(e.id);return 'candidate'
 }
}
