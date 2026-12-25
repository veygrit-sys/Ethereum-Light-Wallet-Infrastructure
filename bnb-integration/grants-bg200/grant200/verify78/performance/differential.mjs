import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {simulateQueueIndexed,simulateQueue} from '../../round1/core.mjs'
import {optimized} from './optimized.mjs'
const p={chain:56,asset:'t',agent:'a',version:'v1',from:1,until:10,revoked:false,limit:'100',single:'60',recipients:['m','n']}
const r={chain:56,asset:'t',agent:'a',version:'v1',units:'1',recipient:'m',id:'0'}
const report={fastBatches:0,fallbackBatches:0,legacyComparisons:0,fullScanComparisons:0,fullScanReasonDifferences:0,verdicts:{},mismatches:0}
function run(rows,policy=p,now=1,fallback=false){
 const observed=optimized(policy,rows,now)
 assert.deepEqual(observed,simulateQueueIndexed(policy,rows,now))
 report.legacyComparisons+=rows.length
 if(fallback)report.fallbackBatches++
 else{
  report.fastBatches++
  const scan=simulateQueue(policy,rows,now)
  assert.deepEqual(observed.reserved,scan.reserved)
  for(let i=0;i<rows.length;i++){
   const a=observed.results[i],b=scan.results[i]
   if(a.reason!==b.reason){
    // The legacy indexed policy checks prior accepted IDs before validating scope.
    assert(a.reason==='replay'&&['scope_or_expiry','policy'].includes(b.reason))
    assert.equal(a.state,b.state);assert.equal(a.action,b.action)
    report.fullScanReasonDifferences++
   }else assert.deepEqual(a,b)
  }
  report.fullScanComparisons+=rows.length
 }
 for(const x of observed.results){
  const key=x.reason??x.state
  report.verdicts[key]=(report.verdicts[key]||0)+1
 }
}
const max=String(2n**256n-1n),above=String(2n**256n)
const invalid=[undefined,null,0,-1,1.5,true,{},[],'','x'.repeat(257)]
const amounts=['0','1','2','59','60','61','100','101','01','1e2','1.2',' 1','1\n','+2','-1',max,above,...invalid]
const changes={agent:['b','|','a|b',...invalid],asset:['u',...invalid],chain:[204,'56',...invalid],version:['v2',...invalid],id:['0','1','__proto__','a'.repeat(256),...invalid],units:amounts,recipient:['m','n','z',...invalid]}
for(const [k,values] of Object.entries(changes))for(const v of values){
 const bad={...r,[k]:v}
 run([bad,bad,r,{...r,id:'1',units:'60'},{...r,id:'2',units:'40'}])
 run([r,bad,{...r,id:'3',units:'59'}])
}
run([{...r,units:max},{...r,id:'next'}],{...p,single:max,limit:max})
run([{...r,chain:204},{...r,chain:204,id:'1',units:'0'}],{...p,chain:204},9)
for(const patch of [{revoked:true},{recipients:null},{single:'01'},{agent:'x|y'},{limit:'01'},{limit:above}]){
 run([r,{...r,id:'1'}],{...p,...patch},1,true)
}
for(const t of [-1,0,10,11,1.5])run([r],p,t,true)
let seed=84591
function next(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n}
const keys=Object.keys(changes)
for(let j=0;j<300;j++){
 const rows=Array.from({length:128},()=>{
   const row={...r,id:String(next(43)),units:String(next(10))}
   if(next(5)<3){const k=keys[next(keys.length)];row[k]=changes[k][next(changes[k].length)]}
   return row
 })
 run(rows,p,1+next(9))
}
for(const k of ['within_declared_budget','budget','policy','scope_or_expiry','replay'])assert(report.verdicts[k]>0)
writeFileSync('differential.json',JSON.stringify(report,null,2)+'\n')
console.log(report)
