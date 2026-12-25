import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
const [method,size]=process.argv.slice(2)
const n=Number(size)
assert(['upstream','local','optimized','compact','detailed'].includes(method)&&[1000,100000].includes(n))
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
// Load all three implementations in every child. No wallet or network dependencies.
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
const {simulateQueueIndexed}=await import('../../round1/core.mjs')
const {optimized}=await import('../performance/optimized.mjs')
const {compact,detailed}=await import('./compact.mjs')
const varied=process.argv[4]==='varied'
function fixture(size){
 let cap=0
 for(let i=0;i<(process.argv[5]==='half'?size/2:size);i++)cap+=varied?1+(i*43)%97:1
 const p={chain:56,asset:fixed,agent:'a',version:'v1',from:0,until:100,revoked:false,limit:String(cap),single:'97',recipients:['m']}
 return {p,rows:Array.from({length:size},(_,i)=>({...p,id:process.argv[6]==='opaque'?'invoice-'+i:String(i),recipient:'m',units:varied?String(1+(i*43)%97):'1'}))}
}
function run({p,rows}){
 if(method==='compact')return Buffer.from(compact(p,rows,0).verdicts.buffer)
 const verdicts=Buffer.alloc(rows.length)
 if(method==='upstream'){
  const tracker=new SessionBudgetTracker({[fixed]:BigInt(p.limit)})
  for(let i=0;i<rows.length;i++){
   const r=rows[i]
   try{tracker.reserve(r.asset,BigInt(r.units));verdicts[i]=1}
   catch(e){if(e.name!=='X402BudgetExhaustedError')throw e}
  }
 }else{
  const {results}=(method==='detailed'?detailed:method==='optimized'?optimized:simulateQueueIndexed)(p,rows,0)
  if(results.length!==rows.length)throw Error('missing verdict')
  for(let i=0;i<rows.length;i++){
   const x=results[i]
   if(x.state==='within_declared_budget')verdicts[i]=1
   else if(x.state!=='hold'||x.reason!=='budget')throw Error('unexpected hold')
  }
 }
 return verdicts
}
const warm=fixture(1000)
for(let i=0;i<3;i++)run(warm)
const batch=fixture(n)
const start=performance.now()
const verdicts=run(batch)
const ms=performance.now()-start
const peakKiB=process.resourceUsage().maxRSS
process.stdout.write(JSON.stringify({method,n,ms,peakKiB,vector:verdicts.toString('base64')}))
