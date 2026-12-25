import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {verifyBatch} from './verify-batch.mjs'
import {runLocalSDK} from './sdk.mjs'
import {openFastLedger} from './ledger-fast.mjs'
import {openBatchLedger} from '../phase3/batch-ledger.mjs'
import {preflightNative} from './preflight-native.mjs'
import {preflight} from '../preflight.mjs'
const dir=process.env.SDK_WORK
if(!dir)throw Error('SDK_WORK fixture directory required')
const read=n=>JSON.parse(readFileSync(join(dir,n+'.json')))
const norm=({results,remaining})=>({results,remaining})
for(const name of ['ordinary','wide']){
 test(name+' signed SDK output matches, durable replay and tampered signature rejects',()=>{
  const d=mkdtempSync(join(tmpdir(),'sdk-'))
  try{const f=join(d,'fast'),r=join(d,'ref'),x=read(name);x.envelopes=x.envelopes.slice(0,8)
   const a=runLocalSDK(x,r,'reference'),b=runLocalSDK(x,f,'native');assert.deepEqual(a,b)
   assert.deepEqual(runLocalSDK(x,r,'reference'),runLocalSDK(x,f,'native'))
   const h=JSON.parse(Buffer.from(x.envelopes[0].header,'base64'));h.payload.signature='0x'+'00'.repeat(65)
   const bad={...x,envelopes:[{...x.envelopes[0],header:Buffer.from(JSON.stringify(h)).toString('base64')}]}
   assert.throws(()=>runLocalSDK(bad,f,'native'),/signature rejected/)
   assert.throws(()=>verifyBatch(x.envelopes,x.policy,x.now,{...x.domain,version:'2'}),/signature rejected/)
  }finally{rmSync(d,{recursive:true,force:true})}
 })
 test(name+' JSON fixed-width adapter and preflight differential mixed errors',()=>{
  const x=read(name),p=x.policy,rows=Array.from({length:400},(_,i)=>({id:'r'+i,chain:p.chain,asset:p.asset,agent:p.agent,recipient:p.recipients[0],revision:p.revision,units:x.envelopes[i%128].requirements.maxAmountRequired}))
  rows[0].chain=338;rows[1].units='01';rows[2].units='0';rows[3].units=String(1n<<256n);rows[4].id=rows[5].id;rows[6].id='';rows[7].units=String(BigInt(p.single)+1n)
  assert.deepEqual(norm(preflightNative(p,rows,100,join(dir,'kernel-cpp'))),norm(preflight(p,rows,100,'wasm')))
 })
}
test('prefetch nonce conflicts rollback and old schema interoperates',()=>{
 const d=mkdtempSync(join(tmpdir(),'sdk-ledger-'));try{const x=read('ordinary'),p=x.policy,rows=verifyBatch(x.envelopes.slice(0,4),p,100,x.domain).map(x=>x.row),file=join(d,'x')
 let l=openFastLedger(file);assert.throws(()=>l.reserveBatch(p,[rows[0],{...rows[0],units:'2'}],100),/nonce conflict/)
 const first=l.reserveBatch(p,rows,100);l.close();l=openBatchLedger(file);const replay=l.reserveBatch(p,rows,100);assert.ok(first.every(x=>x.status==='reserved_local_only'));assert.ok(replay.every(x=>x.status==='duplicate'));l.close()
 }finally{rmSync(d,{recursive:true,force:true})}
})

test('independent concurrent SQLite connections never exceed budget, ordinary and uint256',async()=>{
 const {Worker}=await import('node:worker_threads')
 for(const [name,scale] of [['ordinary',1n],['wide',1n<<80n]]){
  const d=mkdtempSync(join(tmpdir(),'sdk-concurrent-'));try{
   const x=read(name),file=join(d,'db'),p={...x.policy,limit:String(500n*scale),single:String(scale)}
   openFastLedger(file).close()
   const sets=Array.from({length:8},(_,w)=>Array.from({length:400},(_,i)=>({chain:p.chain,asset:p.asset,agent:p.agent,recipient:p.recipients[0],revision:p.revision,units:String(scale),nonce:'0x'+(BigInt(w*400+i)).toString(16).padStart(64,'0')})))
   const results=await Promise.all(sets.map(rows=>new Promise((resolve,reject)=>{
    const w=new Worker(new URL('./ledger-worker.mjs',import.meta.url),{workerData:{file,policy:p,rows}})
    w.once('message',m=>m.error?reject(Error(m.error)):resolve(m.results));w.once('error',reject);w.once('exit',c=>{if(c)reject(Error('worker exit '+c))})
   })))
   assert.equal(results.flat().filter(r=>r.status==='reserved_local_only').length,500)
   assert.equal(results.flat().filter(r=>r.status==='budget_rejected').length,2700)
   const l=openFastLedger(file);try{
    const retry=l.reserveBatch(p,sets.flat().slice(0,400),100);assert.ok(retry.every(r=>r.status==='duplicate'||r.status==='budget_rejected'))
   }finally{l.close()}
  }finally{rmSync(d,{recursive:true,force:true})}
 }
})
