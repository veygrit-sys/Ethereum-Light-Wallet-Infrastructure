import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
import {simulateQueue,simulateQueueIndexed} from './core.mjs'
const folder=resolve(process.env.BNB_BUDGET_SOURCE||new URL('../upstream-budget',import.meta.url).pathname)
for(const [f,sha] of [['budget.ts','3854d0e7b717812cc5fbc95970fd7aeb53d229c0'],['errors.ts','0eaf98e250f8e1f001596f7a737d1270de4fcc01']]){
 const b=readFileSync(resolve(folder,f))
 assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),sha)
}
// Exact upstream source plus an explicit synthetic dependency boundary.
// Only one numeric-only canonical token (no EIP-55 behavior, no wallet/network).
const fixed='0x'+'1'.repeat(40)
const shim='data:text/javascript,'+encodeURIComponent('export function getAddress(x){if(x!=='+JSON.stringify(fixed)+')throw Error("outside fixture");return x}')
const hook=registerHooks({resolve(spec,context,next){
 if(spec==='viem'&&context.parentURL===pathToFileURL(resolve(folder,'budget.ts')).href)return {url:shim,shortCircuit:true}
 if(spec==='./errors.js'&&context.parentURL===pathToFileURL(resolve(folder,'budget.ts')).href)return {url:pathToFileURL(resolve(folder,'errors.ts')).href,shortCircuit:true}
 return next(spec,context)
}})
const {SessionBudgetTracker}=await import(pathToFileURL(resolve(folder,'budget.ts')))
hook.deregister()
function fixture(n){
 const p={chain:56,asset:fixed,agent:'a',version:'v1',from:0,until:100,revoked:false,limit:String(Math.floor(n/2)),single:'1',recipients:['m']}
 const rows=Array.from({length:n},(_,i)=>({...p,id:String(i),recipient:'m',units:'1'}))
 return {p,rows}
}
for(const n of [10,100,1000]){
 const {p,rows}=fixture(n)
 assert.deepEqual(simulateQueueIndexed(p,rows,0),simulateQueue(p,rows,0))
}
for(const n of [1000,100000]){
 const {p,rows}=fixture(n)
 for(const method of ['upstream','local','local','upstream','upstream','local']){
  const t=performance.now()
  let accepted
  if(method==='upstream'){
   const tracker=new SessionBudgetTracker({[fixed]:BigInt(p.limit)});accepted=0
   for(const r of rows){try{tracker.reserve(r.asset,BigInt(r.units));accepted++}catch(e){if(e.name!=='X402BudgetExhaustedError')throw e}}
  }else accepted=simulateQueueIndexed(p,rows,0).reserved.length
  const ms=performance.now()-t
  assert.equal(accepted,Math.floor(n/2))
  console.log(JSON.stringify({method,n,accepted,ms,rss:process.memoryUsage().rss,dependency:'fixed normalized address shim',node:process.version}))
 }
}
