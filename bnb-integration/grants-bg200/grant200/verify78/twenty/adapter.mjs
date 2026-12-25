import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
const folder=resolve(process.env.BNB_BUDGET_SOURCE||'../../upstream-budget')
const pins=[
 [resolve(folder,'budget.ts'),'3854d0e7b717812cc5fbc95970fd7aeb53d229c0'],
 [resolve(folder,'errors.ts'),'0eaf98e250f8e1f001596f7a737d1270de4fcc01'],
 ['../../round1/core.mjs','b74fda5bea8e5feae76ed6cd8cb35da81f567c0f'],
 ['../../modules.mjs','68e79faed2f35eee28ed1fb310569eb981f3d933']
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
import {writeFileSync,renameSync} from 'node:fs'
const {detailed}=await import('../tenfold/sdk.mjs')
const max=(1n<<256n)-1n
const decimal=s=>typeof s==='string'&&s.length<=78&&/^(0|[1-9][0-9]*)$/.test(s)
const text=s=>typeof s==='string'&&s.length>0&&s.length<=256
// No timing advantage from repeated SDK budget exceptions: preflight using
// shadow balances. Tracker reserves every admitted row. Check final spend.
function run({p,rows}){
 detailed(p,[],0)
 if(p.asset!==fixed||!Array.isArray(rows))throw TypeError('outside numeric fixture')
 const cap=BigInt(p.limit),single=BigInt(p.single)
 const tracker=new SessionBudgetTracker({[fixed]:cap})
 const allowed=new Set(p.recipients),seen=new Set(),results=new Array(rows.length),reserved=[]
 let left=cap
 for(let i=0;i<rows.length;i++){
  const r=rows[i]
  let reason
  if(seen.has(r.id))reason='replay'
  else if(r.chain!==p.chain||r.agent!==p.agent||r.asset!==p.asset||r.version!==p.version)reason='scope_or_expiry'
  else if(!text(r.id)||!text(r.recipient)||!allowed.has(r.recipient)||!decimal(r.units))reason='policy'
  else{
   const u=BigInt(r.units)
   if(u>max)reason='policy'
   else if(!u||u>single||u>left)reason='budget'
   else{
    tracker.reserve(r.asset,u)
    left-=u
    seen.add(r.id)
    reserved.push(r)
    results[i]={state:'within_declared_budget',remaining:String(left),action:false}
   }
  }
  if(reason)results[i]={state:'hold',reason,action:false}
 }
 if(tracker.spent(fixed)!==cap-left)throw Error('inconsistent tracker')
 return {results,reserved}
}
const [input,dest,method='sdk']=process.argv.slice(2)
const previous=method==='prior'?(await import('../tenfold/native/index.mjs')).fastJson:null
function processBuffer(b){
 if(previous)return previous(b)
 const v=JSON.parse(b)
 const response=method==='sdk'?run(v):detailed(v.p,v.rows,0)
 return JSON.stringify(response)
}
if(method==='ram-sdk'||method==='ram-cpp'){
 const {reviewBytes}=await import('./index.mjs')
 const source=readFileSync(input)
 const out=Buffer.alloc(3*source.length+64)
 // Both methods start with pre-touched output capacity. No uninitialized bytes.
 out.fill(0xa5,0,2*source.length)
 const start=performance.now()
 let n
 if(method==='ram-cpp'){
  const result=reviewBytes(source,out)
  if(result.path!=='native')throw Error('unexpected fallback')
  n=result.bytes.length
 }else{
  const text=JSON.stringify(run(JSON.parse(source)))
  n=out.write(text,0,out.length,'utf8')
  if(n!==text.length)throw Error('non-ASCII input or short output')
 }
 const ms=performance.now()-start
 const rss=process.resourceUsage().maxRSS
 writeFileSync(dest,out.subarray(0,n),{flag:'wx'})
 console.log(ms.toFixed(6)+','+rss)
}else{
const time=performance.now()
const out=processBuffer(readFileSync(input))
writeFileSync(dest+'.part',out,{flag:'wx'})
renameSync(dest+'.part',dest)
console.log((performance.now()-time).toFixed(6)+','+process.resourceUsage().maxRSS)
}
