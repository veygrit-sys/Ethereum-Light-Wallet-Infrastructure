import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {Worker} from 'node:worker_threads'
import {openCompactLedger} from './compact-ledger.mjs'
import {openStreamLedger} from '../sdk-stream/ledger-lazy.mjs'
for(const scale of [1n,1n<<80n])test('atomic exact tuple ledger '+scale,async()=>{
 const d=mkdtempSync(join(tmpdir(),'compact-'));try{
  const file=join(d,'db'),a='0x'+'12'.repeat(20),b='0x'+'34'.repeat(20),c='0x'+'56'.repeat(20),p={chain:25,asset:a,agent:b,recipients:[c],revision:'r1',limit:String(500n*scale),single:String(2n*scale),from:0,until:200,revoked:false}
  const row=i=>({chain:25,asset:a,agent:b,recipient:c,revision:'r1',units:String(scale),nonce:'0x'+i.toString(16).padStart(64,'0')})
  const l=openCompactLedger(file),old=openStreamLedger(join(d,'old'))
  try{const rr=Array.from({length:150},(_,i)=>row(i));assert.throws(()=>l.reserveBatch(p,[...rr,{...rr[0],units:String(2n*scale)}],100),/nonce conflict/)
   assert.deepEqual(l.reserveBatch(p,rr,100),old.reserveBatch(p,rr,100));assert.deepEqual(l.reserveBatch(p,rr,100),old.reserveBatch(p,rr,100));assert.throws(()=>l.reserveBatch({...p,revision:'r2'},[row(0)],100))
  }finally{l.close();old.close()}
  const sets=Array.from({length:8},(_,w)=>Array.from({length:400},(_,i)=>row(150+w*400+i)))
  const results=await Promise.all(sets.map(rows=>new Promise((res,rej)=>{const w=new Worker(new URL('./ledger-worker.mjs',import.meta.url),{workerData:{file,p,rows}});w.once('message',m=>m.error?rej(Error(m.error)):res(m.results));w.once('error',rej)})))
  assert.equal(results.flat().filter(r=>r.status==='reserved_local_only').length,350)
  assert.equal(results.flat().filter(r=>r.status==='budget_rejected').length,2850)
 }finally{rmSync(d,{recursive:true,force:true})}
})
