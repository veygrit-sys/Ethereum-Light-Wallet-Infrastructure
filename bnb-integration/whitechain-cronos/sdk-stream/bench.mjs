import {readFileSync,createReadStream,createWriteStream,mkdtempSync,rmSync} from 'node:fs'
import {createInterface} from 'node:readline'
import {once} from 'node:events'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {openBatchLedger} from '../phase3/batch-ledger.mjs'
import {openFastLedger} from '../sdk-integrated/ledger-fast.mjs'
import {openStreamLedger} from './ledger.mjs'
const [mode,input,policyPath,output,task='ledger']=process.argv.slice(2),p=JSON.parse(readFileSync(policyPath,'utf8')),d=mkdtempSync(join(tmpdir(),'stream-sdk-'))
const full=mode==='full',open=mode==='stream'?openStreamLedger:mode==='prev'?openFastLedger:openBatchLedger,l=task==='ledger'?open(join(d,'db')):null
const hash=createHash('sha256'),sink=createWriteStream(output),start=performance.now()
let count=0,counts={},batch=[]
async function flush(){
 if(!batch.length)return
 const rows=l?l.reserveBatch(p,batch,100):batch
 for(const r of rows)if(l)counts[r.status]=(counts[r.status]||0)+1
 const line=rows.map(r=>JSON.stringify(r)).join('\n')+'\n'
 hash.update(line);if(!sink.write(line))await once(sink,'drain');count+=batch.length;batch=[]
}
try{
 if(full){const rows=readFileSync(input,'utf8').trimEnd().split('\n').map(JSON.parse);for(const r of rows){batch.push(r);if(batch.length===1024)await flush()}}
 else{const lines=createInterface({input:createReadStream(input),crlfDelay:Infinity});for await(const line of lines){if(Buffer.byteLength(line)>4096)throw Error('row limit');batch.push(JSON.parse(line));if(batch.length===1024)await flush()}}
 await flush();sink.end();await once(sink,'finish')
 const ms=performance.now()-start,peak=Number(readFileSync('/proc/self/status','utf8').match(/^VmHWM:\s+(\d+) kB/m)[1])
 console.log(JSON.stringify({mode,task,count,counts,sha256:hash.digest('hex'),ms,peak_kib:peak}))
}finally{l?.close();rmSync(d,{recursive:true,force:true})}
