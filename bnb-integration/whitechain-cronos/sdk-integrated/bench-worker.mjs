import {readFileSync,writeFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {preflight} from '../preflight.mjs'
import {preflightNative} from './preflight-native.mjs'
import {openBatchLedger} from '../phase3/batch-ledger.mjs'
import {openFastLedger} from './ledger-fast.mjs'
import {runLocalSDK} from './sdk.mjs'
import {verifyBatch} from './verify-batch.mjs'
const [task,mode,input,output,binary]=process.argv.slice(2)
const x=JSON.parse(readFileSync(input,'utf8')),d=mkdtempSync(join(tmpdir(),'sdk-bench-'))
let peak=0,out
try{
 if(task==='preflight'){const r=mode==='reference'?preflight(x.policy,x.rows,x.now,'wasm'):preflightNative(x.policy,x.rows,x.now,binary);out={results:r.results,remaining:r.remaining}}
 else if(task==='ledger'){
  const l=mode==='reference'?openBatchLedger(join(d,'db')):openFastLedger(join(d,'db'));try{out=[];for(let i=0;i<x.rows.length;i+=512)out.push(...l.reserveBatch(x.policy,x.rows.slice(i,i+512),x.now))}finally{l.close()}
 }else if(task==='signature')out=verifyBatch(x.envelopes,x.policy,x.now,x.domain,mode,m=>peak=m.worker_vmhwm_kib)
 else if(task==='integrated')out=runLocalSDK(x,join(d,'db'),mode,m=>peak=m.worker_vmhwm_kib)
 else throw Error('task')
 writeFileSync(output,JSON.stringify(out))
 const hwm=Number(readFileSync('/proc/self/status','utf8').match(/^VmHWM:\s+(\d+) kB/m)[1])
 console.log(JSON.stringify({node_vmhwm_kib:hwm,signature_worker_vmhwm_kib:peak||null,peak_sum_upper_kib:peak?hwm+peak:null}))
}finally{rmSync(d,{recursive:true,force:true})}
