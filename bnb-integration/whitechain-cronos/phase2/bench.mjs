// Same inputs and outputs, JSON in/out, prior local TS vs WASM SDK. No claim of official facilitator performance.
import {preflight} from '../preflight.mjs'
import {openLedger} from './ledger.mjs'
import {performance} from 'node:perf_hooks'
import {createHash} from 'node:crypto'
import {mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
const a='0x'+'11'.repeat(20),b='0x'+'22'.repeat(20),c='0x'+'33'.repeat(20)
const p={chain:25,asset:a,agent:b,revision:'r1',recipients:[c],limit:'1000000',single:'1000',from:0,until:200,revoked:false}
const wide=process.argv[2]==='wide',engine=process.argv[3],n=50000
const policy=wide?{...p,limit:String(1n<<100n),single:String(1n<<90n)}:p
const rows=Array.from({length:n},(_,i)=>({id:'random-'+((i*7919)%n).toString(36),chain:i%11===0?338:25,asset:a,agent:b,revision:'r1',recipient:c,units:String(wide?BigInt(i%2000+1)*(1n<<75n):i%1500+1)}))
const input=JSON.stringify({policy,rows})
function run(){const q=JSON.parse(input),r=preflight(q.policy,q.rows,100,engine);return JSON.stringify({results:r.results,remaining:r.remaining})}
run();const samples=[];let output
for(let i=0;i<7;i++){const t=performance.now();output=run();samples.push(performance.now()-t)}
console.log(JSON.stringify({mode:wide?'wide':'ordinary',engine,rows:n,samples_ms:samples,median_ms:[...samples].sort((a,b)=>a-b)[3],output_sha256:createHash('sha256').update(output).digest('hex'),input_bytes:Buffer.byteLength(input),output_bytes:Buffer.byteLength(output),process_max_rss_kib:process.resourceUsage().maxRSS,scope:'local existing preflight SDK; no facilitator or remote I/O'}))
