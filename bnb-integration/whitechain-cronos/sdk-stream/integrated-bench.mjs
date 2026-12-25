import {readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {openSDK} from './sdk.mjs'
const [dir,profile,mode,nRaw]=process.argv.slice(2),n=Number(nRaw),x=JSON.parse(readFileSync(join(dir,profile+'.json'),'utf8')),d=mkdtempSync(join(tmpdir(),'sdk-int-')),start=performance.now(),sdk=openSDK(join(d,'ledger'),mode)
let h=createHash('sha256'),cnt={},count=0
try{
 for(let i=0;i<n;i+=128){
  const e=Array.from({length:Math.min(128,n-i)},(_,j)=>x.envelopes[(i+j)%x.envelopes.length])
  const r=await sdk.reserve({...x,envelopes:e})
  for(const v of r.results){cnt[v.status]=(cnt[v.status]||0)+1;count++}
  h.update(JSON.stringify(r))
 }
 await sdk.close();console.log(JSON.stringify({profile,mode,rows:count,distinct:x.envelopes.length,counts:cnt,sha256:h.digest('hex'),ms:performance.now()-start,scope:'JSON x402 envelope/policy check, persistent Python IPC, SQLite FULL WAL, output hashing, repeated authorizations; not file I/O or settlement'}))
}finally{await sdk.close();rmSync(d,{recursive:true,force:true})}
