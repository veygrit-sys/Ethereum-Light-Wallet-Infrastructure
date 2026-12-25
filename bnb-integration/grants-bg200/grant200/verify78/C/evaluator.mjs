import * as m from '../../round1/core.mjs'
import {assetReview} from '../../modules.mjs'
import {existsSync} from 'node:fs'
import {createInterface} from 'node:readline'
const dir=existsSync(new URL('../../audit80/cas.mjs',import.meta.url))?'audit80':'round3'
const {projectBalance}=await import('../../'+dir+'/cas.mjs')
const policy={chain:56,asset:'asset1',version:'v1',maxAge:10}
const sample={...policy,known:20,priceAt:20,validUntil:30,eligible:true,revoked:false,units:'100',numerator:'1',denominator:'1'}
const read=(extra,at=20,scope=policy)=>assetReview(scope,{...sample,...extra},at)
const ok=x=>x.state==='snapshot_matches_declared_rule'
function disclose(role,record,wanted){
 const allowed=new Map([['owner',['id','amount','date']],['auditor',['amount','date']],['user',['date']]])
 return m.project(record,(allowed.get(role)||[]).filter(x=>wanted.includes(x)))
}
function dateRows(rows,t){
 const asof=m.latest(rows,t)
 return Array.isArray(asof)?asof:null
}
function transfer(rows,t){
 const log=m.visible(rows,t)
 if(log.some(x=>x.value==='cancel'))return 'cancelled'
 return log.some(x=>x.value==='send')?'observed':'unseen'
}
function liquidity(rows){
 const dedup=new Map()
 for(const x of rows){
  const id=m.canonical([x.pool,x.at,x.asset])
  if(dedup.has(id)&&dedup.get(id)!==x.units)return null
  dedup.set(id,x.units)
 }
 return String([...dedup.values()].reduce((a,b)=>a+BigInt(b),0n))
}
const evaluate={
 C02:({t,until,eligible,revoked})=>ok(read({validUntil:until,eligible,revoked},t)),
 C04:({scope,record})=>ok(read(record,20,{...policy,...scope})),
 C05:({known,priceAt,now})=>ok(read({known,priceAt},now)),
 C07:x=>{const v=read(x);return ok(v)?[v.floorValue,v.remainder,v.denominator]:null},
 C08:({rows,t})=>dateRows(rows,t)?.map(x=>x.value)??null,
 C09:rows=>m.amountSummary(rows).T,
 C13:({role,record,fields})=>disclose(role,record,fields),
 C15:liquidity,
 C16:providers=>providers.map(x=>{const y=read(x);return ok(y)?y.floorValue:null}),
 C17:s=>{
   const units=JSON.parse(m.canonical({units:s})).units
   return ok(read({units}))?BigInt(units).toString(16):null
 },
 C01:({role,record})=>disclose(role,record,Object.keys(record)),
 C03:({rows,t})=>transfer(rows,t),
 C06:({quotes,t,units})=>{
   const record=dateRows(quotes,t)?.[0]
   if(!record)return null
   const r=read({...record,units},t)
   return ok(r)?[units,r.floorValue]:null
 },
 C10:({rootAt,priceAt})=>m.fresh(rootAt,20,5)&&ok(read({priceAt})),
 C11:({rows,t})=>{
   const selected=dateRows(rows,t)
   if(!selected)return null
   if(!selected.length)return '0'
   const x=m.amountSummary(selected).T
   return String(BigInt(x.observed)-BigInt(x.refund))
 },
 C12:({all,subset})=>{
   const a=new Set(all.map(r=>r.id)), b=new Set(subset.map(r=>r.id))
   const diff=[...a].filter(i=>!b.has(i))
   if(a.size!==all.length||b.size!==subset.length||diff.length!==1||
     subset.some(x=>!all.some(y=>y.id===x.id&&y.units===x.units)))return null
   const sum=rows=>rows.reduce((s,r)=>s+BigInt(r.units),0n)
   return [diff[0],String(sum(all)-sum(subset))]
 },
 C14:rows=>m.sourceRoots(rows).count??null,
 C18:({rules,at,code,region})=>{
   const rule=dateRows(rules,at)?.find(r=>r.key===region)
   if(!rule)return [false,false]
   const decision=read({version:code,known:at,priceAt:at,validUntil:at+1},at,{...policy,version:rule.value})
   return [ok(decision),decision.legalCompliance===true]
 },
 C19:({raw,multiplier,variant,registryActive})=>{
   const block='0x'+'f'.repeat(64)
   const v=projectBalance({raw:BigInt(raw),multiplier:BigInt(multiplier),variant,registryActive,
     chain:56,block,multiplierBlock:block})
   return v.state==='view_only'?[v.raw,v.ui,v.verified,v.action]:null
 }
}
for await(const line of createInterface({input:process.stdin})){
 const [id,x]=JSON.parse(line)
 console.log(JSON.stringify(evaluate[id](x)))
}
