// Fixed-history snapshot only. Never use candidate as settlement authority.
const address=x=>typeof x==='string' && /^0x[0-9a-fA-F]{40}$/.test(x)
const valid=x=>x && [56,204].includes(x.chain)&&address(x.token)&&address(x.to)&&typeof x.units==='string'&&/^[1-9][0-9]{0,77}$/.test(x.units)&&BigInt(x.units)<2n**256n
const route=x=>[x.chain,x.token.toLowerCase(),x.to.toLowerCase()].join('/')
function insert(map,k,v){if(!map.has(k))map.set(k,[]);map.get(k).push(v)}
export function reconcile(bills,events,linear=false){
 const ids=new Set(), routes=new Map(), groups=new Map(),claims=new Map()
 for(const b of bills){
  if(!valid(b)||typeof b.id!=='string'||!b.id.trim()||ids.has(b.id))throw Error('Invalid invoice')
  ids.add(b.id);if(!linear)insert(routes,route(b),b)
 }
 const out=events.map(()=>({state:'invalid'}))
 events.forEach((e,i)=>{
  if(!valid(e)||typeof e.tx!=='string'||!/^0x[0-9a-fA-F]{64}$/.test(e.tx)||!Number.isSafeInteger(e.log)||e.log<0||!['removed','pending','observed'].includes(e.status))throw Error('Incomplete snapshot')
  insert(groups,[e.chain,e.tx.toLowerCase(),e.log].join('/'),i)
 })
 for(const ix of groups.values()){
  const mark=state=>ix.forEach(i=>out[i]={state})
  const x=events[ix[0]],k=route(x)
  if(ix.some(i=>events[i].status==='removed')){mark('removed');continue}
  if(ix.some(i=>route(events[i])!==k||events[i].units!==x.units)){mark('conflict');continue}
  const active=ix.filter(i=>events[i].status==='observed')
  if(!active.length){mark('pending');continue}
  const bs=linear?bills.filter(b=>route(b)===k):routes.get(k)||[]
  if(bs.length!==1){mark(bs.length?'ambiguous':'unmatched');continue}
  const b=bs[0]
  insert(claims,b.id,{ix,active,b,x})
 }
 for(const list of claims.values()){
  for(const {ix,active,b,x} of list){
   if(list.length>1){ix.forEach(i=>out[i]={state:'multiple'});continue}
   ix.forEach(i=>out[i]={state:events[i].status==='pending'?'pending':'duplicate'})
   out[active[0]]=x.units===b.units?{state:'candidate',invoice:b.id}:{state:BigInt(x.units)<BigInt(b.units)?'under':'over'}
  }
 }
 return out
}
