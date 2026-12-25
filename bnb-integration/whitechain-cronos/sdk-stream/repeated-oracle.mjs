// Independent old reference: first epoch and steady replay epoch, then exact repeated byte hash.
// Workload-specific check, not general proof and not a measured million-row reference run.
import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {verifyBatch} from '../sdk-integrated/verify-batch.mjs'
import {openBatchLedger} from '../phase3/batch-ledger.mjs'
const [dir,profile,nRaw]=process.argv.slice(2),n=Number(nRaw),x=JSON.parse(readFileSync(join(dir,profile+'.json'),'utf8')),d=mkdtempSync(join(tmpdir(),'sdk-oracle-')),l=openBatchLedger(join(d,'db')),h=createHash('sha256'),cnt={}
try{
 const v=verifyBatch(x.envelopes,x.policy,x.now,x.domain,'reference')
 const epoch=()=>({results:l.reserveBatch(x.policy,v.map(s=>s.row),x.now).map((t,i)=>({...t,verification:v[i].verification,digest:v[i].digest,action:false})),settlement:false})
 const first=epoch(),steady=epoch(),third=epoch()
 if(JSON.stringify(steady)!==JSON.stringify(third)||steady.results.some(r=>r.status==='reserved_local_only'))throw Error('not a stable replay epoch')
 for(let i=0;i<n;i+=128){const r=i===0?first:steady;const out={results:r.results.slice(0,Math.min(128,n-i)),settlement:false};h.update(JSON.stringify(out));for(const v of out.results)cnt[v.status]=(cnt[v.status]||0)+1}
 console.log(JSON.stringify({profile,rows:n,distinct:v.length,sha256:h.digest('hex'),counts:cnt,scope:'old reference verified 128 distinct authorizations; independent first/steady/third epoch, computed repeated output hash, not a million-row reference timing'}))
}finally{l.close();rmSync(d,{recursive:true,force:true})}
