import assert from 'node:assert/strict'
import {fastJson,controlJson} from './index.mjs'
import {detailed} from '../sdk.mjs'

const policy={chain:56,asset:'0x'+'1'.repeat(40),agent:'a',version:'v1',from:0,until:100,revoked:false,limit:'100',single:'97',recipients:['m']}
const row=(id,u,p=policy)=>({chain:p.chain,asset:p.asset,agent:p.agent,version:p.version,recipient:p.recipients[0],id:String(id),units:String(u)})
const request=(rows,p=policy)=>Buffer.from(JSON.stringify({p,rows}))
const expected=b=>{
 const {p,rows}=JSON.parse(b)
 return Buffer.from(JSON.stringify(detailed(p,rows,0)))
}
let total=0,entered=0,errors=0
function check(input,fast=false){
 total++
 const before=Buffer.from(input)
 let answer
 try{answer=expected(input)}catch(error){
  assert.throws(()=>fastJson(input),error.constructor)
  errors++
  return
 }
 assert(fastJson(input).equals(answer))
 const active=[]
 class Tracker{
  reserve(asset,amount){active.push([asset,amount])}
  spent(asset){return active.reduce((s,[key,u])=>s+(key===asset?u:0n),0n)}
 }
 assert(controlJson(input,Tracker).equals(answer))
 if(fast){
  const {p,rows}=JSON.parse(input)
  assert.deepEqual(active,rows.map(r=>[p.asset,BigInt(r.units)]))
  entered++
 }else assert.equal(active.length,0)
 assert(input.equals(before))
}
for(const chain of [56,204]){
 for(const varied of [false,true]){
  for(const n of [1,2,9,10,63,64,65,1025]){
   const p={...policy,chain,asset:'記号"\\\t',agent:'改行\nも可',recipients:['受取人"']}
   const rows=Array.from({length:n},(_,i)=>row(i*9,varied?1+(43*i)%97:1,p))
   p.limit=String(rows.reduce((sum,r)=>sum+Number(r.units),0))
   check(request(rows,p),true)
   check(request(rows,{...p,limit:'9007199254740991',single:'9007199254740991'}),true)
  }
 }
}
check(request([row(0,1),row(1,1)]),true)
check(request([row(0,100000000000000),row(999999999999999,999999999999999)],{...policy,limit:'9007199254740991',single:'999999999999999'}),true)
check(request([]))
for(const units of ['0','01','-1','1.0','1e0','１','98','1000000000000000','1"',"2\\3",'','+2'])check(request([row(0,units)]))
for(const id of ['00','-1','00.1','1e0','１','1000000000000000','1"','1\\2',''])check(request([row(id,1)]))
for(const patch of [{chain:204},{recipient:'x'},{asset:'y'},{agent:'x'},{version:'other'},{memo:'extra'},{id:1},{units:1},{units:null}]){
 check(request([row(0,1),{...row(1,1),...patch}]))
}
for(const patch of [{limit:'01'},{limit:'9007199254740992'},{single:'0'},{recipients:['m','n']},{revoked:true},{from:1},{until:0}]){
 check(request([row(0,1)],{...policy,...patch}))
}
check(request([row(1,1),row(1,2)]))
check(request([row(1,1),row(0,2)]))
check(request([row(0,60),row(1,41),row(2,40)]))
check(request([{id:'0',...row(0,1)}]))
check(request([row(1,2)],{...policy,extra:{a:1,rows:[]}}))
check(Buffer.from(JSON.stringify({rows:[row(0,1)],p:policy})))
check(Buffer.from(JSON.stringify({p:policy,rows:[row(1,2)]},null,2)))
const canonical=request([row(0,1),row(1,2)])
const s=canonical.toString()
for(const [at,sub] of [['"units":"1"','"units":"2","units":"1"'],['},{"chain":', '}, {"chain":'],['"id":"0"','"id":"\\u0030"'],['}]}','},]}'],['},{"chain":','{"chain":'],['"units"', '"q"']]){
 check(Buffer.from(s.replace(at,sub)))
}
for(let i=0;i<canonical.length;i++)check(canonical.subarray(0,i))
const shared=Buffer.from(new SharedArrayBuffer(canonical.length))
shared.set(canonical)
check(shared)
const sample=Buffer.from(canonical),copy=fastJson(sample)
sample.fill(0)
assert(copy.equals(expected(canonical)))
console.log(JSON.stringify({total,entered,errors}))
