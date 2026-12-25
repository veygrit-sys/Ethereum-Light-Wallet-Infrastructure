import {factReview} from './modules.mjs'
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
// independent sort/scan reference on valid synthetic records for one claim
function reference(rows,claim,t){
 const x=rows.filter(r=>r.claim===claim&&r.known<=t&&r.effective<=t).sort((a,b)=>a.root.localeCompare(b.root)||b.known-a.known)
 let roots=0;const proposed=new Set()
 for(let i=0;i<x.length;){
  const root=x[i].root,known=x[i].known
  roots++
  while(i<x.length&&x[i].root===root){
   if(x[i].known===known)proposed.add(x[i].value)
   i++
  }
 }
 if(roots<2)return {state:'hold',reason:'insufficient_declared_roots',action:false}
 if(proposed.size!==1)return {state:'hold',reason:'conflict',action:false}
 return {state:'declared_evidence_agrees',declaredRoots:roots,proposed:[...proposed][0],truthVerified:false,action:false}
}
for(const n of [10000,100000]){
 const records=Array.from({length:n},(_,i)=>({root:'root'+(i%1000),claim:'event',known:i,effective:0,value:i%7!==0}))
 for(let k=0;k<6;k++){
  const indexed=k%2===0,fn=indexed?factReview:reference,start=performance.now(),result=fn(records,'event',n)
  const ms=performance.now()-start
  assert.deepEqual(result,reference(records,'event',n))
  console.log(JSON.stringify({n,trial:k,method:indexed?'map':'sort',ms,rss:process.memoryUsage().rss,result:result.state}))
 }
}
