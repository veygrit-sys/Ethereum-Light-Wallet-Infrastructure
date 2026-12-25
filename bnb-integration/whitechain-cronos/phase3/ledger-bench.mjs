import {openLedger} from '../phase2/ledger.mjs'
import {openBatchLedger} from './batch-ledger.mjs'
import {performance} from 'node:perf_hooks'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
export const p0={chain:25,asset:'0x'+'11'.repeat(20),agent:'0x'+'22'.repeat(20),revision:'r1',recipients:['0x'+'33'.repeat(20),'0x'+'44'.repeat(20)],limit:'220000',single:'1000',from:0,until:200,revoked:false}
export function workload(i,p,wide=false){const j=i%9000;return {chain:p.chain,asset:p.asset,agent:p.agent,revision:p.revision,recipient:p.recipients[j%2],units:String(BigInt(j%97+1)*(wide?1n<<80n:1n)),nonce:'0x'+((j*7919)%9001).toString(16).padStart(64,'0')}}
if(process.argv[2]){
 const mode=process.argv[2],wide=process.argv[3]==='wide',N=12000,chunk=512
 const p=wide?{...p0,limit:String(220000n<<80n),single:String(1000n<<80n)}:p0
 let records=0;const samples=[];let hashes=[],counts=[]
 for(let t=0;t<5;t++){
  const dir=mkdtempSync(join(tmpdir(),'ledger-bench-'));const f=join(dir,'ledger')
  const hash=createHash('sha256');let stat={};let l=mode==='single'?openLedger(f):openBatchLedger(f)
  const start=performance.now()
  for(let i=0;i<N;i+=chunk){
   // Identical chunk JSON input/output. No materialization of whole workload in either path.
   const input=JSON.stringify(Array.from({length:Math.min(chunk,N-i)},(_,k)=>workload(i+k,p,wide)))
   const rows=JSON.parse(input)
   const out=mode==='single'?rows.map(r=>l.reserve(p,r,100)):l.reserveBatch(p,rows,100)
   hash.update(JSON.stringify(out));for(const r of out)stat[r.status]=(stat[r.status]??0)+1
  }
  l.close();samples.push(performance.now()-start);hashes.push(hash.digest('hex'));counts.push(stat);rmSync(dir,{recursive:true,force:true})
 }
 if(new Set(hashes).size!==1)throw Error('nonrepeatable')
 console.log(JSON.stringify({mode,wide,rows:N,chunk,samples_ms:samples,median_ms:[...samples].sort((a,b)=>a-b)[2],maxRSS_KiB:process.resourceUsage().maxRSS,output_sha256:hashes[0],counts:counts[0],durability:'FULL synchronous, successful chunks compared; batch atomicity differs from per-row commit'}))
}
