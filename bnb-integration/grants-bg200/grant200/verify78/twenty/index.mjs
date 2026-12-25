// Ordinary immutable input. No authorization, persistent ledger or network.
import {createRequire} from 'node:module'
import {join,resolve} from 'node:path'
import {detailed} from '../tenfold/sdk.mjs'
import {spawnSync} from 'node:child_process'
import {readFileSync,writeFileSync,renameSync,rmSync,statSync,mkdtempSync} from 'node:fs'
import {dirname} from 'node:path'
const root=process.env.BUDGET_BUILD
if(!root)throw Error('build the offline reviewer and set BUDGET_BUILD')
const binding=createRequire(import.meta.url)(resolve(root,'review.node'))
export function fallback(bytes){
 const {p,rows}=JSON.parse(bytes)
 return Buffer.from(JSON.stringify(detailed(p,rows,0)))
}
export function reviewBytes(input,scratch){
 if(!Buffer.isBuffer(input)||!(input.buffer instanceof ArrayBuffer)||input.buffer.resizable)throw TypeError('immutable ordinary input required')
 if(scratch!==undefined&&(!Buffer.isBuffer(scratch)||!(scratch.buffer instanceof ArrayBuffer)||scratch.buffer.resizable||input.buffer===scratch.buffer))throw TypeError('separate buffer required')
 if(!scratch&&input.length>256*1024*1024)return {path:'fallback',bytes:fallback(input)}
 const buffer=scratch??Buffer.alloc(3*input.length+64)
 const n=binding.review(input,buffer)
 return n?{path:'native',bytes:buffer.subarray(0,n)}:{path:'fallback',bytes:fallback(input)}
}
export function reviewFile(src,dst){
 const a=statSync(src)
 let b
 try{b=statSync(dst)}catch(e){if(e.code!=='ENOENT')throw e}
 if(!a.isFile()||(b&&a.dev===b.dev&&a.ino===b.ino))throw Error('distinct ordinary files required')
 const r=spawnSync(resolve(root,'review'),[src,dst],{encoding:'utf8'})
 if(r.error)throw r.error
 if(r.status===0)return 'native'
 if(r.status!==3)throw Error('review failed')
 const bytes=fallback(readFileSync(src))
 const dir=mkdtempSync(join(dirname(dst),'.review-'))
 try{
  const stage=join(dir,'result')
  writeFileSync(stage,bytes,{flag:'wx',mode:0o600})
  renameSync(stage,dst)
 }finally{rmSync(dir,{recursive:true,force:true})}
 return 'fallback'
}
