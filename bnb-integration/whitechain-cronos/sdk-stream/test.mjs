import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,mkdtempSync,rmSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {Worker} from 'node:worker_threads'
const {openStreamLedger}=await import(process.env.SDK_LAZY==='1'?'./ledger-lazy.mjs':'./ledger.mjs')
import {openBatchLedger} from '../phase3/batch-ledger.mjs'
import {openSDK} from './sdk.mjs'
import {rows} from './stream.mjs'
const dir=process.env.SDK_WORK
const read=n=>JSON.parse(readFileSync(join(dir,n+'.json')))
for(const name of ['ordinary','wide']){
 test(name+' persistent SDK matches previous implementation; cached signatures do not bypass policy',async()=>{
  const d=mkdtempSync(join(tmpdir(),'sdk-stream-'));const a=openSDK(join(d,'a'),'previous'),b=openSDK(join(d,'b'),'cached')
  try{const x=read(name);x.envelopes=x.envelopes.slice(0,64)
   for(let i=0;i<3;i++)assert.deepEqual(await a.reserve(x),await b.reserve(x))
   await assert.rejects(b.reserve({...x,now:1000}))
   const h=JSON.parse(Buffer.from(x.envelopes[0].header,'base64'));h.payload.signature=h.payload.signature.slice(0,-2)+(h.payload.signature.endsWith('1b')?'1c':'1b')
   await assert.rejects(b.reserve({...x,envelopes:[{...x.envelopes[0],header:Buffer.from(JSON.stringify(h)).toString('base64')}]}),/signature rejected/)
  }finally{await a.close();await b.close();rmSync(d,{recursive:true,force:true})}
 })
 test(name+' concurrent independent connections stay within budget and interoperate',async()=>{
  const d=mkdtempSync(join(tmpdir(),'sdk-stream-'));try{
   const x=read(name),scale=name==='ordinary'?1n:1n<<80n,file=join(d,'db'),p={...x.policy,limit:String(500n*scale),single:String(2n*scale)}
   openStreamLedger(file).close()
   const sets=Array.from({length:8},(_,w)=>Array.from({length:400},(_,i)=>({chain:p.chain,asset:p.asset,agent:p.agent,recipient:p.recipients[0],revision:p.revision,units:String(scale),nonce:'0x'+(BigInt(w*400+i)).toString(16).padStart(64,'0')})))
   const results=await Promise.all(sets.map(rows=>new Promise((resolve,reject)=>{const w=new Worker(new URL('./worker.mjs',import.meta.url),{workerData:{file,p,rows}});w.once('message',m=>m.error?reject(Error(m.error)):resolve(m.results));w.once('error',reject)})))
   assert.equal(results.flat().filter(r=>r.status==='reserved_local_only').length,500)
   const old=openBatchLedger(file);try{const retry=old.reserveBatch(p,sets[0],100);assert.ok(retry.every(r=>r.status==='duplicate'||r.status==='budget_rejected'))}finally{old.close()}
  }finally{rmSync(d,{recursive:true,force:true})}
 })
}
test('bounded reader checks UTF-8, width and incomplete line',()=>{const d=mkdtempSync(join(tmpdir(),'sdk-rows-'));try{const f=join(d,'file');writeFileSync(f,'{"a":1}\n{"a":2}');assert.deepEqual([...rows(f)],[{a:1},{a:2}]);writeFileSync(f,'x'.repeat(4097));assert.throws(()=>[...rows(f)],/row limit/);writeFileSync(f,Buffer.from([0xff,10]));assert.throws(()=>[...rows(f)])}finally{rmSync(d,{recursive:true,force:true})}})
test('multi-insert rollback, schema and newline rejection',()=>{const d=mkdtempSync(join(tmpdir(),'sdk-rollback-'));try{const p={...read('ordinary').policy,limit:'1000',single:'2'},f=join(d,'db'),l=openStreamLedger(f),rr=Array.from({length:150},(_,i)=>({chain:p.chain,asset:p.asset,agent:p.agent,recipient:p.recipients[0],revision:p.revision,units:'1',nonce:'0x'+i.toString(16).padStart(64,'0')}))
 try{assert.throws(()=>l.reserveBatch(p,[...rr,{...rr[0],units:'2'}],100),/nonce conflict/);assert.throws(()=>l.reserveBatch(p,[{...rr[0],units:'1\n'}],100));assert.ok(l.reserveBatch(p,rr,100).every(x=>x.status==='reserved_local_only'))}finally{l.close()}
 const old=openBatchLedger(f);try{assert.ok(old.reserveBatch(p,rr,100).every(x=>x.status==='duplicate'))}finally{old.close()}
 }finally{rmSync(d,{recursive:true,force:true})}})
