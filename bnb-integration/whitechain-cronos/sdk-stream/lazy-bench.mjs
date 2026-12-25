import {readFileSync,openSync,closeSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {openStreamLedger} from './ledger-lazy.mjs'
import {openBatchLedger} from '../phase3/batch-ledger.mjs'
import {openFastLedger} from '../sdk-integrated/ledger-fast.mjs'
import {rows,writeAll} from './stream.mjs'
const [mode,input,policyPath,output,task='ledger']=process.argv.slice(2),p=JSON.parse(readFileSync(policyPath,'utf8')),d=mkdtempSync(join(tmpdir(),'sdk-bounded-'))
const l=task==='ledger'?(mode==='previous'?openFastLedger:mode==='reference'?openBatchLedger:openStreamLedger)(join(d,'db')):null
const fd=openSync(output,'w'),hash=createHash('sha256'),start=performance.now();let count=0,batch=[],counts={}
function flush(){
 if(!batch.length)return
 const rr=l?l.reserveBatch(p,batch,100):batch
 for(const r of rr)if(l)counts[r.status]=(counts[r.status]||0)+1
 const b=Buffer.from(rr.map(r=>JSON.stringify(r)).join('\n')+'\n')
 hash.update(b);writeAll(fd,b);count+=batch.length;batch=[]
}
try{for(const r of rows(input)){batch.push(r);if(batch.length===1024)flush()}flush();const peak=Number(readFileSync('/proc/self/status','utf8').match(/^VmHWM:\s+(\d+) kB/m)[1]);console.log(JSON.stringify({mode,task,count,counts,sha256:hash.digest('hex'),ms:performance.now()-start,peak_kib:peak,heap_limit_mib:32}))}finally{closeSync(fd);l?.close();rmSync(d,{recursive:true,force:true})}
