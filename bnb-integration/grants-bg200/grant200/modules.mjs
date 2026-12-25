// Four offline, read-only evidence evaluators. No wallet, transfer, attestation verifier,
// compliance certification, or outcome settlement. Input identity/provenance is assumed.
const integer=x=>typeof x==='string'&&/^(0|[1-9][0-9]{0,77})$/.test(x)&&BigInt(x)<2n**256n
const str=x=>typeof x==='string'&&x.length>0&&x.length<=256
const time=x=>Number.isSafeInteger(x)&&x>=0
const key=x=>[x.chain,x.asset,x.agent,x.version].join('|')
const hold=reason=>({state:'hold',reason,action:false})
function scope(x){return x&&[56,204].includes(x.chain)&&[x.asset,x.agent,x.version].every(v=>str(v)&&!v.includes('|'))}
export function budgetReview(p,r,reservations,now){
 try{
 if(!scope(p)||!scope(r)||key(p)!==key(r)||!time(now)||!time(p.from)||!time(p.until)||p.from>now||now>=p.until||p.revoked!==false)return hold('scope_or_expiry')
 if(![p.limit,p.single,r.units].every(integer)||!str(r.id)||!str(r.recipient)||!Array.isArray(p.recipients)||!p.recipients.includes(r.recipient))return hold('policy')
 if(!Array.isArray(reservations))return hold('ledger')
 const seen=new Set();let used=0n
 for(const e of reservations){
  if(!scope(e)||key(e)!==key(p)||!str(e.id)||!integer(e.units)||seen.has(e.id))return hold('ledger')
  seen.add(e.id);used+=BigInt(e.units)
 }
 if(seen.has(r.id))return hold('replay')
 const amount=BigInt(r.units)
 if(amount===0n||amount>BigInt(p.single)||used+amount>BigInt(p.limit))return hold('budget')
 return {state:'within_declared_budget',remaining:String(BigInt(p.limit)-used-amount),action:false}
 }catch{return hold('invalid')}
}
const bindings=['chain','model','preprocess','input','output','nonce','version']
export function inferenceReview(expected,evidence,now){
 if(!expected||!evidence||!time(now)||![56,204].includes(expected.chain)||!bindings.slice(1).every(k=>str(expected[k]))||!bindings.every(k=>expected[k]===evidence[k]))return hold('binding')
 if(!time(evidence.issued)||!time(evidence.until)||evidence.issued>now||now>=evidence.until)return hold('freshness')
 if(!['tee','zk','tee+zk'].includes(evidence.kind))return hold('kind')
 // This is metadata compatibility only, even if caller supplies 'verified'.
 return {state:'metadata_match',kind:evidence.kind,cryptographicVerification:false,action:false}
}
export function assetReview(scope,record,now){
 try{
 if(!scope||!record||!time(now)||![56,204].includes(scope.chain)||!str(scope.asset)||!str(scope.version)||!['chain','asset','version'].every(k=>scope[k]===record[k]))return hold('scope')
 if(!time(record.known)||!time(record.validUntil)||record.known>now||now>=record.validUntil||record.eligible!==true||record.revoked!==false)return hold('policy_snapshot')
 if(!integer(record.units)||!integer(record.numerator)||!integer(record.denominator)||BigInt(record.denominator)===0n)return hold('valuation')
 if(!time(record.priceAt)||!time(scope.maxAge)||record.priceAt>record.known||record.priceAt>now||now-record.priceAt>scope.maxAge)return hold('price_age')
 const total=BigInt(record.units)*BigInt(record.numerator),den=BigInt(record.denominator)
 return {state:'snapshot_matches_declared_rule',floorValue:(total/den).toString(),remainder:(total%den).toString(),denominator:den.toString(),legalCompliance:false,action:false}
 }catch{return hold('invalid')}
}
// root means declared upstream; it is not an independently verified identity.
// Restrict to a single neutral proposition and exact observed snapshot time.
export function factReview(records,claim,asOf,minRoots=2){
 if(!Array.isArray(records)||!str(claim)||!time(asOf)||!Number.isSafeInteger(minRoots)||minRoots<2)return hold('scope')
 const roots=new Map()
 for(const r of records){
  if(!r||!str(r.claim)||!str(r.root)||!time(r.effective)||!time(r.known)||typeof r.value!=='boolean'||r.effective>r.known)return hold('record')
  if(r.claim!==claim||r.known>asOf||r.effective>asOf)continue
  const prev=roots.get(r.root)
  if(!prev||r.known>prev.known)roots.set(r.root,{known:r.known,values:new Set([r.value])})
  else if(r.known===prev.known)prev.values.add(r.value)
 }
 if(roots.size<minRoots)return hold('insufficient_declared_roots')
 const values=new Set()
 for(const v of roots.values())for(const x of v.values)values.add(x)
 if(values.size!==1)return hold('conflict')
 return {state:'declared_evidence_agrees',declaredRoots:roots.size,proposed:[...values][0],truthVerified:false,action:false}
}
