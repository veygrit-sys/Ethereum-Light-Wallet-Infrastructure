// Integration only: existing decoders and matcher are injected, never copied.
export function createSDK({decode,compareProviders,reconcile}){
 if (![decode,compareProviders,reconcile].every(x=>typeof x==='function'))throw Error('missing pinned dependency')
 return function review({bills,requests,groups}){
  if(!Array.isArray(requests)||!requests.length||!Array.isArray(bills))return {state:'hold',reason:'empty_scope',settlement:false}
  const locations=new Map(),txs=new Set(),events=[]
  try{
   for(const r of requests){
    const k=r.chain+':'+r.tx.toLowerCase()
    if(txs.has(k))return {state:'hold',reason:'duplicate_request',settlement:false}
    txs.add(k)
    const a=compareProviders(r.chain,r.tx,groups,r.samples)
    if(a.state!=='observed_agreement')return {state:'hold',reason:a.reason,settlement:false}
    const d=decode({chain:r.chain,tx:r.tx,receipt:r.samples[0].receipt})
    if(d.state!=='observed')return {state:'hold',reason:'decode',settlement:false}
    const loc=r.chain+':'+d.height
    if(locations.has(loc)&&locations.get(loc)!==d.block)return {state:'hold',reason:'fork',settlement:false}
    locations.set(loc,d.block)
    events.push(...d.events)
   }
   return {state:'rpc_observed',settlement:false,verified:false,observations:events.length,classified:reconcile(bills,events)}
  }catch{return {state:'hold',reason:'invalid_input',settlement:false}}
 }
}
// JSON string dictionary: preserve order and exact input; not a proof codec.
export function pack(xs){
 if(!Array.isArray(xs)||!xs.every(x=>typeof x==='string'))throw Error('string sequence')
 const index=new Map(),dict=[],refs=[]
 for(const x of xs){if(!index.has(x)){index.set(x,dict.length);dict.push(x)}refs.push(index.get(x))}
 return {dict,refs}
}
export function unpack({dict,refs},max=1000000){
 if(!Number.isSafeInteger(max)||max<0||!Array.isArray(dict)||!Array.isArray(refs)||dict.length>max||refs.length>max||!dict.every(x=>typeof x==='string')||new Set(dict).size!==dict.length)throw Error('invalid dictionary')
 return refs.map(i=>{if(!Number.isSafeInteger(i)||i<0||i>=dict.length)throw Error('invalid ref');return dict[i]})
}
export function encode(xs){
 const dict={version:1,kind:'dict',...pack(xs)},plain={version:1,kind:'plain',values:xs}
 const d=JSON.stringify(dict),p=JSON.stringify(plain)
 return new TextEncoder().encode(d).length<new TextEncoder().encode(p).length?d:p
}
export function restore(s,max=1000000){
 const o=JSON.parse(s)
 if(o.version!==1)throw Error('unsupported codec')
 if(o.kind==='dict')return unpack(o,max)
 if(o.kind==='plain'&&Array.isArray(o.values)&&o.values.length<=max&&o.values.every(x=>typeof x==='string'))return o.values
 throw Error('invalid envelope')
}
