import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {openSDK} from './sdk.mjs'
import {verifyBatch} from '../sdk-integrated/verify-batch.mjs'
import {openBatchLedger} from '../phase3/batch-ledger.mjs'
function reference(file){const l=openBatchLedger(file);return {reserve:async x=>{const v=verifyBatch(x.envelopes,x.policy,x.now,x.domain,'reference'),r=l.reserveBatch(x.policy,v.map(s=>s.row),x.now);return {results:r.map((t,i)=>({...t,verification:v[i].verification,digest:v[i].digest,action:false})),settlement:false}},close:async()=>{if(!l.closed){l.close();l.closed=true}}}}
const [dir,profile,mode,nRaw]=process.argv.slice(2),n=Number(nRaw),x=JSON.parse(readFileSync(join(dir,profile+'.json'),'utf8')),d=mkdtempSync(join(tmpdir(),'sdk-int-')),start=performance.now(),sdk=mode==='original'?reference(join(d,'ledger')):openSDK(join(d,'ledger'),mode)
let h=createHash('sha256'),cnt={},count=0
try{
 for(let i=0;i<n;i+=128){
  const e=Array.from({length:Math.min(128,n-i)},(_,j)=>x.envelopes[(i+j)%x.envelopes.length])
  const r=await sdk.reserve({...x,envelopes:e})
  for(const v of r.results){cnt[v.status]=(cnt[v.status]||0)+1;count++}
  h.update(JSON.stringify(r))
 }
 await sdk.close();console.log(JSON.stringify({profile,mode,rows:count,distinct:x.envelopes.length,counts:cnt,sha256:h.digest('hex'),ms:performance.now()-start,scope:'JSON x402 envelope/policy check, original subprocess per batch versus persistent Python IPC, SQLite FULL WAL, output hashing, repeated authorizations; not file I/O or settlement'}))
}finally{await sdk.close();rmSync(d,{recursive:true,force:true})}
