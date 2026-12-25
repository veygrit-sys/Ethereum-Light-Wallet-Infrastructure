import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
const folder=resolve(process.env.BNB_BUDGET_SOURCE||'../../../upstream-budget')
const pins=[
 [resolve(folder,'budget.ts'),'3854d0e7b717812cc5fbc95970fd7aeb53d229c0'],
 [resolve(folder,'errors.ts'),'0eaf98e250f8e1f001596f7a737d1270de4fcc01'],
 ['../../../round1/core.mjs','b74fda5bea8e5feae76ed6cd8cb35da81f567c0f'],
 ['../../../modules.mjs','68e79faed2f35eee28ed1fb310569eb981f3d933']
]
for(const [f,sha] of pins){
 const b=readFileSync(f)
 assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),sha)
}
// Load all implementations in every child. No wallet or network dependencies.
const fixed='0x'+'1'.repeat(40)
const shim='data:text/javascript,'+encodeURIComponent('export function getAddress(x){if(x!=='+JSON.stringify(fixed)+')throw Error("outside fixture");return x}')
const hook=registerHooks({resolve(spec,context,next){
 if(context.parentURL===pathToFileURL(pins[0][0]).href){
  if(spec==='viem')return {url:shim,shortCircuit:true}
  if(spec==='./errors.js')return {url:pathToFileURL(pins[1][0]).href,shortCircuit:true}
 }
 return next(spec,context)
}})
const {SessionBudgetTracker}=await import(pathToFileURL(pins[0][0]))
hook.deregister()
// Include the previously checked Lean cross-runtime test. Input IDs are unique.
// The official comparator only implements the budget check, so enforce single
// and positive amounts in this adapter before calling its public reserve API.
const {inputs,output}=await import('./cross.mjs')
const {encode,expand,packed,detailed}=await import('../sdk.mjs')
const {packedInto,allocate}=await import('../packed-native/slab.mjs')
const {fastJson,controlJson}=await import('../native/index.mjs')
let calls=0,guarded=0,refusals=0,nativeBatches=0,packetBatches=0
for(const [j,[limit,single,...xs]] of inputs.entries()){
 const p={chain:56,asset:fixed,agent:'a',version:'v1',from:0,until:100,revoked:false,limit,single,recipients:['m']}
 const rows=xs.map((units,i)=>({chain:56,asset:fixed,agent:'a',version:'v1',recipient:'m',id:String(i),units}))
 const full=detailed(p,rows,0)
 const cap=BigInt(limit)
 const tracker=new SessionBudgetTracker({[fixed]:cap})
 const history=xs.map((s,i)=>{
  const amount=BigInt(s)
  let accepted=false
  if(amount===0n||amount>BigInt(single))guarded++
  else{
   calls++
   try{tracker.reserve(fixed,amount);accepted=true}
   catch(e){if(e.name!=='X402BudgetExhaustedError')throw e;refusals++}
  }
  const left=cap-tracker.spent(fixed)
  const r=full.results[i]
  assert.equal(r.state,accepted?'within_declared_budget':'hold')
  if(accepted)assert.equal(r.remaining,String(left))
  else assert.equal(r.reason,'budget')
  return String(Number(accepted))+String(left)
 })
 assert.equal([...history,String(cap-tracker.spent(fixed))].join(','),output[j])
 const input=Buffer.from(JSON.stringify({p,rows}))
 const expected=Buffer.from(JSON.stringify(full))
 assert(fastJson(input).equals(expected))
 let ran=false
 class Observe extends SessionBudgetTracker{reserve(...args){ran=true;return super.reserve(...args)}}
 assert(controlJson(input,Observe).equals(expected))
 if(ran)nativeBatches++
 if(xs.every(s=>BigInt(s)<=4294967295n)&&[limit,single].every(s=>Number.isSafeInteger(Number(s)))){
  const source=encode(p,rows),packet=packed(p,source,0)
  assert.deepEqual(packedInto(p,source,0,allocate(rows.length,source.length)),packet)
  assert.deepEqual(expand(p,packet,0),full)
  packetBatches++
 }
}
console.log(JSON.stringify({batches:inputs.length,calls,guarded,refusals,nativeBatches,packetBatches,mismatch:0}))
