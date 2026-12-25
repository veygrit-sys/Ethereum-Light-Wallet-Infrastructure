import {readFileSync,openSync,closeSync,mkdtempSync,rmSync,statSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {openCompactLedger} from './compact-ledger.mjs'
import {openStreamLedger} from '../sdk-stream/ledger-lazy.mjs'
import {rows,writeAll} from '../sdk-stream/stream.mjs'
const [mode,input,policyPath,output,profile]=process.argv.slice(2),p=JSON.parse(readFileSync(policyPath,'utf8')),d=mkdtempSync(join(tmpdir(),'sdk-compact-'))
const path=join(d,'db'),l=(mode==='compact'?openCompactLedger:openStreamLedger)(path)
const fd=openSync(output,'w'),hash=createHash('sha256'),start=performance.now();let count=0,batch=[],counts={}
function flush(){if(!batch.length)return;const rr=l.reserveBatch(p,batch,100);for(const r of rr)counts[r.status]=(counts[r.status]||0)+1;const b=Buffer.from(rr.map(r=>JSON.stringify(r)).join('\n')+'\n');hash.update(b);writeAll(fd,b);count+=batch.length;batch=[]}
try{for(const r of rows(input)){batch.push(r);if(batch.length===1024)flush()}flush();l.close();const peak=Number(readFileSync('/proc/self/status','utf8').match(/^VmHWM:\s+(\d+) kB/m)[1]);console.log(JSON.stringify({profile,mode,count,counts,sha256:hash.digest('hex'),ms:performance.now()-start,peak_kib:peak,db_bytes:statSync(path).size}))}finally{closeSync(fd);rmSync(d,{recursive:true,force:true})}
