import {test} from 'node:test'
import assert from 'node:assert/strict'
import {openBatchLedger} from './batch-ledger.mjs'
import {openLedger} from '../phase2/ledger.mjs'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {p0,workload} from './ledger-bench.mjs'
test('batch and per-row results including replay and rejected budgets; interoperable schema',()=>{
 const d=mkdtempSync(join(tmpdir(),'batch-test-'))
 try{const p={...p0,limit:'400'};let a=openLedger(join(d,'a')),b=openBatchLedger(join(d,'b'));const rows=Array.from({length:100},(_,i)=>workload(i,p))
 assert.deepEqual(b.reserveBatch(p,rows,100),rows.map(r=>a.reserve(p,r,100)));assert.deepEqual(b.reserveBatch(p,rows,100),rows.map(r=>a.reserve(p,r,100)));a.close();b.close()
 b=openLedger(join(d,'b'));assert.equal(b.reserve(p,rows[0],100).status,'duplicate');b.close()
 }finally{rmSync(d,{recursive:true,force:true})}
})
test('conflicting nonce rolls back full chunk, then allows legitimate retry',()=>{
 const d=mkdtempSync(join(tmpdir(),'batch-test-'))
 try{const b=openBatchLedger(join(d,'b')),p={...p0,limit:'100'},r=workload(1,p)
 assert.throws(()=>b.reserveBatch(p,[r,{...r,units:'3'}],100),/nonce conflict/)
 assert.equal(b.reserveBatch(p,[r],100)[0].remaining,'98');b.close()
 }finally{rmSync(d,{recursive:true,force:true})}
})
test('8 independent batched writers; duplicates and budget limit never overspend',async()=>{
 const {Worker}=await import('node:worker_threads')
 const d=mkdtempSync(join(tmpdir(),'batch-parallel-')),file=join(d,'db'),p={...p0,limit:'1000'}
 openBatchLedger(file).close()
 try{
  const jobs=Array.from({length:8},(_,w)=>new Promise((res,rej)=>{
   const rows=Array.from({length:400},(_,i)=>({...workload((w*250+i)%2000,p),units:'1'}))
   const worker=new Worker(new URL('./batch-worker.mjs',import.meta.url),{workerData:{p,rows,file}})
   worker.on('message',res);worker.on('error',rej);worker.on('exit',n=>{if(n)rej(Error('worker '+n))})
  }))
  const all=(await Promise.all(jobs)).flat()
  assert.equal(all.length,3200);assert.equal(all.filter(x=>x.status==='reserved_local_only').length,1000);assert.ok(all.every(r=>r.action===false))
  const l=openBatchLedger(file);assert.equal(l.reserveBatch(p,[{...workload(8999,p),units:'1'}],100)[0].status,'budget_rejected');l.close()
 }finally{rmSync(d,{recursive:true,force:true})}
})
