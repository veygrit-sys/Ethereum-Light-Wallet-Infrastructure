import * as m from '../round1/core.mjs'
import * as sdk from '../modules.mjs'
import assert from 'node:assert/strict'
const eq=assert.deepEqual,h=x=>eq(x.state,'hold')
const p={chain:56,asset:'token',agent:'one',version:'v1',from:0,until:100,revoked:false,limit:'100',single:'100',recipients:['merchant','second']}
const r={...p,id:'r',recipient:'merchant',units:'60'}
const ap={requestDigest:m.digest(r),until:100,revoked:false}
const ok=x=>eq(x.state,'within_declared_budget')
ok(m.preflight(p,r,[],1,ap))
for(const [key,value] of Object.entries({recipient:'second',asset:'other',chain:204,units:'59',until:99,agent:'two'})){
 const q={...r,[key]:value};h(m.preflight(q,q,[],1,ap))
}
for(const now of [49,50,51]){
 const result=m.preflight({...p,revoked:now>=50},r,[],now,ap)
 ;(now<50?ok:h)(result)
}
for(const chain of [56,204])for(const asset of ['token','other']){
 const q={...r,chain,asset}
 h(sdk.budgetReview(q,q,[{...q,id:'s',units:'41'}],10))
 if(chain!==56||asset!=='token')h(sdk.budgetReview(q,q,[{...r,id:'s'}],10))
}
for(const events of [['cancel','received'],['received','cancel']])for(const now of [99,100,101])for(const ruleVersion of ['v1','v2']){
 const y=m.lifecycle({received:events.includes('received'),canceled:events.includes('cancel'),disputed:false,now,until:100,ruleVersion})
 h(y);eq(y.ruleVersion,ruleVersion)
}
eq(m.assignEvidence(Array.from({length:5},(_,i)=>({key:'tx',invoice:'i',response:i}))).unique,1)
h(m.assignEvidence([{key:'tx',invoice:'x402'},{key:'tx',invoice:'job'}]))
const cost=m.amountSummary(['observed','pending','fee','fee'].map((state,i)=>({key:String(i),asset:'T',units:['100','20','3','1'][i],state}))).T
eq(BigInt(cost.observed)+BigInt(cost.pending)+BigInt(cost.fee),124n)
eq(Object.keys(sdk).sort(),['assetReview','budgetReview','factReview','inferenceReview'])
const e={chain:56,model:'m',preprocess:'p',input:'i',output:'o',nonce:'n',version:'v1'}
const proof={...e,issued:0,until:20,kind:'tee',verifierVersion:'v'}
const b=(patch={},now=10)=>m.metadata(e,{...proof,...patch},now,['v'],[])
for(const patch of [{kind:'other'},{preprocess:'truncate'},{preprocess:'fill'},{verifierVersion:'old-key'},{verifierVersion:'old-measurement'},{chain:204},{input:'other-root'},{issued:11},{until:10}])h(b(patch))
for(const t of [19,20,21])eq(b({},t).state,t<20?'metadata_match':'hold')
for(const kind of ['tee','zk','tee+zk'])eq(b({kind}).cryptographicVerification,false)
const logs=[],errors=[]
for(let i=0;i<256;i++){
 errors.push(m.model(i)-.75*i)
 const secret='secret-'+i
 const reason=i%2?b({input:secret}):b({model:secret},30)
 const msg=JSON.stringify(m.publicDiagnostic(reason.state==='metadata_match'))
 assert(!msg.includes(secret));logs.push(msg)
}
eq(new Set(logs).size,1);eq(Math.max(...errors),.5);eq(Math.min(...errors),-.25)
const expired=(rows,now)=>rows.filter(x=>now>=x.until).map(x=>x.id)
eq(expired([9,10,11].map(t=>({id:t,until:t})),10),[9,10])
const agree=xs=>xs.length>=2&&xs.every(x=>b(x).state==='metadata_match')
eq(agree([proof,{...proof,output:'mismatch'}]),false);eq(agree([proof,proof]),true)
console.log({diagnosticBytes:logs[0].length,majorityCorrect:logs.length/2,withMessageCorrect:[...new Set(logs)].reduce((s,k)=>s+Math.max(...[0,1].map(a=>logs.filter((v,i)=>v===k&&i%2===a).length)),0),n:256,maxError:Math.max(...errors),minError:Math.min(...errors)})
const sc={chain:56,asset:'T',version:'v1',maxAge:10}
const rec={...sc,known:20,validUntil:21,eligible:true,revoked:false,units:String(2n**256n-1n),numerator:'17',denominator:'13',priceAt:10}
for(const t of [19,20,21])for(const priceAt of [9,10,undefined])for(const root of [9,10,undefined]){
 const out=m.fresh(root,20,10)?sdk.assetReview(sc,{...rec,priceAt,validUntil:t},20):m.hold('root')
 if(t===21&&priceAt===10&&root===10){
 eq(BigInt(out.floorValue)*13n+BigInt(out.remainder),BigInt(rec.units)*17n)
 assert(BigInt(out.remainder)<13n);eq(out.legalCompliance,false)
 }else h(out)
}
for(const version of ['v1','v2']){
 const out=sdk.assetReview({...sc,version},{...rec,version},20)
 eq(out.legalCompliance,false)
}
for(const units of ['0','1',String(2n**256n-2n),rec.units])eq(JSON.parse(m.canonical({units})).units,units)
h(sdk.assetReview(sc,{...rec,units:String(2n**256n)},20))
for(const fields of [['id'],['id','amount'],['id','amount','date']]){
 const obj=m.project({id:'alias',amount:4,date:2,secret:1},fields);eq(Object.keys(obj),fields)
}
const entry=(key,known,value)=>({key,known,effective:1,value})
const history=[entry('sale',1,100),entry('refund',32,-30),entry('sale',33,0)]
for(const rows of [history,[...history].reverse()])for(const [day,total] of [[31,100],[32,70],[33,-30]])eq(m.latest(rows,day).reduce((s,x)=>s+x.value,0),total)
for(const n of [2,3,10]){
 const vals=Array.from({length:n},(_,i)=>i+11)
 const sum=xs=>xs.reduce((a,b)=>a+b,0)
 eq(sum(vals)-sum(vals.slice(1)),vals[0])
}
eq(m.sourceRoots(['a','a','b'].map(root=>({root}))).count,2)
const head=m.seal(history),tip=head.at(-1).hash
for(let i=0;i<head.length;i++)h(m.replay(head.filter((_,j)=>i!==j),tip,head.length))
eq(m.replay(JSON.parse(JSON.stringify(head)),tip,3).records,history)
const parent={a:'x',b:'y',c:'x',y:'x'}
function upstream(x){const seen=new Set();while(Object.hasOwn(parent,x)){if(seen.has(x))return '';seen.add(x);x=parent[x]}return x}
eq(m.sourceRoots(['a','b','c'].map(x=>({root:upstream(x)}))).count,1)
const f={root:'x',claim:'c',known:1,effective:1,value:true}
for(const n of [1,3,5]){
 const facts=[...Array(n).fill(f),{...f,root:'y'}]
 eq(sdk.factReview(facts,'c',1),sdk.factReview([f,{...f,root:'y'}],'c',1))
}
for(const n of [10000,100000]){
 const rows=Array.from({length:n},(_,i)=>entry('k'+i%1000,i+1,i))
 const t=performance.now(),actual=m.latest(rows,n-100),ms=performance.now()-t
 const t2=performance.now(),ref=Array.from({length:1000},(_,i)=>rows.findLast(r=>r.key==='k'+i&&r.known<=n-100)).sort((a,b)=>a.key<b.key?-1:1)
 const refMs=performance.now()-t2;eq(actual,ref)
 const ambiguous=m.latest([...rows,entry('k0',n-999,-1)],n)
 h(ambiguous)
 console.log({n,ms,refMs,normalHold:Number(!Array.isArray(actual)),conflictHold:Number(ambiguous.state==='hold')})
}
import {indexed} from './index.mjs'
for(const n of [1000,10000,100000]){
 const rows=Array.from({length:n},(_,i)=>entry('k'+i%1000,i+1,i))
 const t=performance.now(),fast=indexed(rows,n),ms=performance.now()-t
 eq(fast,m.latest(rows,n));eq(indexed(rows.reverse(),n),fast)
 const bad=[...rows,entry('k0',n-999,-1)]
 h(indexed(bad,n));eq(indexed([...bad,entry('k0',n+1,42)],n+1),m.latest([...bad,entry('k0',n+1,42)],n+1))
 console.log({n,indexMs:ms})
}
for(const [received,fee] of [[99,1],[98,0],[101,0],[100,0]]){
 const totals=m.amountSummary([{key:'a',asset:'T',state:'observed',units:String(received)},{key:'b',asset:'T',state:'fee',units:String(fee)}])
 eq(BigInt(totals.T.observed)===100n,received===100)
}
for(const until of [99,100,101])for(const disputed of [true,false]){
 const out=m.lifecycle({received:true,canceled:false,disputed,now:100,until,ruleVersion:'v'})
 eq(out.state,until>100&&!disputed?'review_candidate':'hold');eq(out.action,false)
}
for(const state of ['observed','pending','removed']){
 const s=m.amountSummary([{key:'k',state,asset:'T',units:'7'}])
 eq(s.T.observed,state==='observed'?'7':'0')
}
for(const role of ['owner','auditor','user']){
 const permissions={owner:['id','units'],auditor:['units'],user:['id']}
 const x=m.project({id:'a',units:1,secret:2},permissions[role])
 eq(x,[{id:'a',units:1},{units:1},{id:'a'}][['owner','auditor','user'].indexOf(role)])
}
for(const n of [9,10,11]){
 const current=sdk.assetReview(sc,{...rec,known:10,priceAt:9,validUntil:11},n)
 eq(current.state,n===10?'snapshot_matches_declared_rule':'hold')
}
const old=sdk.assetReview(sc,rec,20),changed=sdk.assetReview(sc,{...rec,numerator:'18'},20)
assert.notEqual(old.floorValue,changed.floorValue);eq(rec.units,String(2n**256n-1n))
for(const time of [9,10,11]){
 const objection={known:time,effective:time,key:'appeal',value:'pending'}
 eq(indexed([objection],10).length,time<=10?1:0)
 eq(indexed([objection],11)[0].value,'pending')
}
for(const seen of [[],[0],[0,3],[0,1,2,3]])eq(m.coverage(seen,0,4).missing,[0,1,2,3].filter(x=>!seen.includes(x)).length)
for(const state of ['ai','appeal','human']){
 const result=sdk.factReview([{...f,state},{...f,state,root:'y'}],'c',1)
 eq(result.truthVerified,false);eq(result.action,false)
}
