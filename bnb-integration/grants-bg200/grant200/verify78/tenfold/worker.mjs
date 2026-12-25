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
const {detailed:prior}=await import('../allfit/compact.mjs')
const {frame,response,packed,detailed,expand,encode}=await import('./sdk.mjs')
const [mode,method,kind]=process.argv.slice(2)
const json=mode==='json', binary=mode==='binary'||mode==='steady'
assert(['json','binary','steady','objects'].includes(mode))
assert(['fixed','varied'].includes(kind))
assert(['sdk','new',...(binary?[]:['prior']),...(json?['bridge']:[])].includes(method))
function fixture(n){
 let cap=0
 const rows=Array.from({length:n},(_,i)=>{
  const u=kind==='varied'?1+(i*43)%97:1
  cap+=u
  return {chain:56,asset:fixed,agent:'a',version:'v1',recipient:'m',id:String(i),units:String(u)}
 })
 const p={chain:56,asset:fixed,agent:'a',version:'v1',from:0,until:100,revoked:false,limit:String(cap),single:'97',recipients:['m']}
 if(json)return Buffer.from(JSON.stringify({p,rows}))
 if(binary)return {p,bytes:encode(p,rows)}
 return {p,rows}
}
function run(input){
 const {p,rows,bytes}=json?JSON.parse(input):input
 if(binary){
  if(method==='new')return packed(p,bytes,0)
  const b=frame(p,bytes,0,true), {out,balances}=response(b)
  let left=Number(p.limit)
  const tracker=new SessionBudgetTracker({[fixed]:BigInt(p.limit)})
  for(let i=0;i<b.n;i++){
   const u=b.units[i]
   tracker.reserve(p.asset,BigInt(u))
   left-=u
   balances[i]=left
  }
  if(tracker.spent(fixed)!==BigInt(p.limit)-BigInt(left))throw Error('inconsistent tracker')
  return out
 }
 const n=rows.length,vec=json?null:Buffer.alloc(n)
 let z
 if(method==='sdk'){
  const tracker=new SessionBudgetTracker({[fixed]:BigInt(p.limit)})
  let left=Number(p.limit)
  const results=json?new Array(n):null
  for(let i=0;i<n;i++){
   const r=rows[i]
   tracker.reserve(r.asset,BigInt(r.units))
   if(!json)vec[i]=1
   else {
    left-=Number(r.units)
    results[i]={state:'within_declared_budget',remaining:String(left),action:false}
   }
  }
  if(!json)return vec
  if(tracker.spent(fixed)!==BigInt(p.limit)-BigInt(left))throw Error('inconsistent tracker')
  z={results,reserved:rows.slice()}
 }else if(method==='bridge')z=expand(p,packed(p,encode(p,rows),0),0)
 else z=(method==='prior'?prior:detailed)(p,rows,0)
 if(json)return Buffer.from(JSON.stringify(z))
 for(let i=0;i<n;i++)if(z.results[i].state==='within_declared_budget')vec[i]=1
 return vec
}
const warm=fixture(1000),batch=fixture(100000)
for(let i=0;i<3;i++)run(warm)
if(mode==='steady')for(let i=0;i<8;i++)run(batch)
const start=performance.now()
const out=run(batch)
const ms=performance.now()-start
const rss=process.resourceUsage().maxRSS
// Correctness and hashing excluded from clock and peak sample.
let bytesIn=0
if(json||binary){
 const z=json?JSON.parse(out):expand(batch.p,out,0)
 const {p,rows}=json?JSON.parse(batch):fixtureFromBinary(batch)
 bytesIn=json?batch.length:batch.bytes.length
 let cap=BigInt(p.limit)
 assert.equal(z.results.length,100000)
 assert.equal(z.reserved.length,100000)
 for(let i=0;i<rows.length;i++){
  cap-=BigInt(rows[i].units)
  const v=z.results[i]
  if(v.state!=='within_declared_budget'||v.remaining!==String(cap)||v.action!==false)throw Error('history '+i)
  const r=z.reserved[i]
  if(r.id!==String(i)||r.units!==rows[i].units||r.agent!==p.agent||r.asset!==fixed||r.chain!==56||r.version!==p.version||r.recipient!=='m')throw Error('reserved '+i)
 }
 assert.equal(cap,0n)
}else assert(out.equals(Buffer.alloc(100000,1)))
function fixtureFromBinary({p}){
 return {p,rows:Array.from({length:100000},(_,i)=>({units:String(kind==='fixed'?1:1+i*43%97)}))}
}
console.log([ms.toFixed(6),rss,bytesIn,out.length,createHash('sha256').update(out).digest('hex')].join(','))
