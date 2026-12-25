import {existsSync,readFileSync,renameSync,writeFileSync} from 'node:fs'
import {factReview} from '../../modules.mjs'
import {canonical,digest,hold,sourceRoots,seal,replay} from '../../round1/core.mjs'
export const {indexed}=await import(existsSync('../../audit80/index.mjs')?'../../audit80/index.mjs':'../../round3/index.mjs')
const tick=t=>Number.isSafeInteger(t)&&t>=0
const label=x=>typeof x==='string'&&x.trim().length>0
export function rootOf(path) {
  if(!Array.isArray(path)||!path.length||!path.every(label)||new Set(path).size!==path.length)return null
  return path.at(-1)
}
export function groups(paths){return sourceRoots(paths.map(path=>({root:rootOf(path)})))}
export function review(rows,cutoff,deadline,appeals=[],human=false){
  if(!tick(cutoff)||!tick(deadline)||typeof human!=='boolean')return hold('bad_request')
  const unique=new Map()
  for(const r of rows){
    if(![r.published,r.known,r.effective].every(tick))return hold('bad_time')
    if(Math.max(r.published,r.known,r.effective)>cutoff)continue
    if(!label(r.id)||!label(r.uri)||typeof r.content!=='string'||typeof r.value!=='boolean')return hold('bad_document')
    const root=rootOf(r.path)
    if(!root)return hold('unknown_origin')
    if(unique.has(r.id)&&canonical(unique.get(r.id).record)!==canonical(r))return hold('id_conflict')
    unique.set(r.id,{record:r,root})
  }
  const facts=[...unique.values()].map(({record,root})=>({...record,root,claim:'subject'}))
  const vote=factReview(facts,'subject',cutoff)
  if(appeals.some(a=>!tick(a.received)))return hold('bad_appeal')
  const pending=appeals.filter(a=>a.received<=cutoff)
  const late=pending.filter(a=>a.received>=deadline).length
  // No assertion or automatic resolution. All objections require review.
  const reason=pending.length?'pending_objection':vote.reason??(human?'human_reviewed':'awaiting_review')
  return {reason,pending:pending.length,late,documents:unique.size,
          proposal:pending.length?null:vote.proposed??null,truthVerified:false,action:false}
}
export function addVersion(history,uri,content){
  const record={uri,content,version:history.filter(x=>x.uri===uri).length+1}
  return [...history,{...record,ref:digest(record)}]
}
// Single writer. Test cutpoints around one same-directory atomic rename.
export function publish(file,rows,cutpoint=()=>{}){
  const bytes=JSON.stringify(seal(rows)),stage=file+'.new'
  writeFileSync(stage,bytes.slice(0,bytes.length>>1))
  cutpoint('partial')
  writeFileSync(stage,bytes,{flush:true})
  cutpoint('staged')
  renameSync(stage,file)
  cutpoint('before_notify')
}
export function recover(file,tip,n){
  return replay(JSON.parse(readFileSync(file)),tip,n)
}
export function normalize(rows){
  const valid=[],held=[]
  for(let i=0;i<rows.length;i++){
    const r=rows[i]
    if(!tick(r.known)||!tick(r.effective)||r.known<r.effective||!label(r.key)||typeof r.value!=='boolean'){held.push(i);continue}
    valid.push({key:r.key.trim(),effective:r.effective,known:r.known,value:r.value})
  }
  return {valid,held}
}
export function encode(rows){
  const slots=new Map(),dict=[],ids=[]
  for(const r of rows){
    if(!slots.has(r)){slots.set(r,dict.length);dict.push(r)}
    ids.push(slots.get(r))
  }
  return {dict,ids}
}
export function decode({dict,ids}){return ids.map(i=>dict[i])}
