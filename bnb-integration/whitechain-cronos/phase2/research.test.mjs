import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {Worker} from 'node:worker_threads'
import {openLedger} from './ledger.mjs'
import {makeVerifyRequest} from './x402.mjs'
const a='0xf951ec28187d9e5ca673da8fe6757e6f0be5f77c',b='0x'+'22'.repeat(20),c='0x'+'33'.repeat(20)
const p={chain:25,asset:a,agent:b,revision:'r1',recipients:[c],limit:'1000',single:'1000',from:0,until:200,revoked:false}
const row=(i,units='1')=>({chain:25,asset:a,agent:b,revision:'r1',recipient:c,units,nonce:'0x'+i.toString(16).padStart(64,'0')})
function worker(file,rows){return new Promise((res,rej)=>{const w=new Worker(new URL('./ledger-worker.mjs',import.meta.url),{workerData:{file,policy:p,rows}});w.on('message',res);w.on('error',rej);w.on('exit',n=>{if(n)rej(Error('worker '+n))})})}
test('8 independent SQLite connections, 3200 attempts, 2000 distinct nonces, exact 1000 reservations',async()=>{
 const dir=mkdtempSync(join(tmpdir(),'cronos-'));const file=join(dir,'db');openLedger(file).close()
 try{const groups=await Promise.all(Array.from({length:8},(_,w)=>worker(file,Array.from({length:400},(_,i)=>row((w*250+i)%2000)))))
 const all=groups.flat();assert.equal(all.length,3200);assert.equal(all.filter(x=>x.status==='reserved_local_only').length,1000);assert.ok(all.every(x=>!x.action))
 const l=openLedger(file);assert.equal(l.reserve(p,row(55555),100).status,'budget_rejected');l.close()
 }finally{rmSync(dir,{recursive:true,force:true})}
})
test('reopen, exact nonce replay, altered amount and scope rejected, revision cannot reset',()=>{
 const dir=mkdtempSync(join(tmpdir(),'cronos-'));const f=join(dir,'db')
 try{let l=openLedger(f);assert.equal(l.reserve(p,row(1,'600'),100).remaining,'400');l.close();l=openLedger(f)
 assert.equal(l.reserve(p,row(1,'600'),100).status,'duplicate');assert.throws(()=>l.reserve(p,row(1,'601'),100),/nonce conflict/)
 assert.throws(()=>l.reserve({...p,revision:'r2'},{...row(2),revision:'r2'},100),/policy changed/)
 assert.equal(l.reserve(p,row(2,'401'),100).status,'budget_rejected');assert.equal(l.reserve(p,row(3,'400'),100).remaining,'0');l.close()
 }finally{rmSync(dir,{recursive:true,force:true})}
})
const req={scheme:'exact',network:'cronos-mainnet',asset:a,payTo:c,maxAmountRequired:'100',maxTimeoutSeconds:120}
const payload={from:b,to:c,asset:a,value:'100',validAfter:1,validBefore:180,nonce:row(5).nonce,signature:'0x'+'00'.repeat(65)}
const encoded=(h={})=>Buffer.from(JSON.stringify({x402Version:1,scheme:'exact',network:'cronos-mainnet',payload,...h})).toString('base64')
test('documented x402 v1 verify envelope; fake signature stays unverified',()=>{
 const x=makeVerifyRequest(encoded(),req,p,100);assert.equal(x.request.path,'/v2/x402/verify');assert.equal(x.row.units,'100');assert.equal(x.verification,'not_verified');assert.equal(x.action,false)
})
test('x402 adversarial envelope and requirement binding',()=>{
 for(const h of [{x402Version:2},{scheme:'upto'},{network:'cronos-testnet'},{payload:{...payload,to:b}},{payload:{...payload,asset:b}},{payload:{...payload,value:'101'}},{payload:{...payload,validBefore:100}},{payload:{...payload,nonce:'0x00'}},{payload:{...payload,signature:'0x00'}}])assert.throws(()=>makeVerifyRequest(encoded(h),req,p,100))
 assert.throws(()=>makeVerifyRequest(encoded()+'!',req,p,100))
 assert.throws(()=>makeVerifyRequest(encoded(),{...req,maxAmountRequired:'101'},p,100))
})
test('testnet payload and duplicate JSON keys rejected',()=>{
 const t='0xc01efaaf7c5c61bebfaeb358e1161b537b8bc0e0'
 const tp={...p,chain:338,asset:t}, tr={...req,network:'cronos-testnet',asset:t}
 const h=encoded({network:'cronos-testnet',payload:{...payload,asset:t}})
 assert.equal(makeVerifyRequest(h,tr,tp,100).row.chain,338)
 assert.throws(()=>makeVerifyRequest(h,tr,p,100))
 const duplicate=Buffer.from(Buffer.from(encoded(),'base64').toString().replace('"x402Version":1','"x402Version":2,"x402Version":1')).toString('base64')
 assert.throws(()=>makeVerifyRequest(duplicate,req,p,100),/noncanonical/)
})
test('process exit with uncommitted debit rolls back',async()=>{
 const {spawnSync}=await import('node:child_process')
 const dir=mkdtempSync(join(tmpdir(),'cronos-'));const f=join(dir,'db')
 try{let l=openLedger(f);assert.equal(l.reserve(p,row(1,'600'),100).remaining,'400');l.close()
 const child=spawnSync(process.execPath,['--input-type=module','-e',"import {DatabaseSync} from 'node:sqlite';const d=new DatabaseSync(process.argv[1]);d.exec(\"BEGIN IMMEDIATE; UPDATE budgets SET remaining='0'\");process.exit(17)",f])
 assert.equal(child.status,17);l=openLedger(f);assert.equal(l.reserve(p,row(2,'400'),100).remaining,'0');l.close()
 }finally{rmSync(dir,{recursive:true,force:true})}
})
