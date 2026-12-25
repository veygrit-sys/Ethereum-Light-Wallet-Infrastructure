import {createSDK,pack,unpack,encode,restore} from './sdk.mjs'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
const stage=process.env.STAGE1_DIR||'../stage1'
const verification=process.env.RECEIPT_DIR||stage+'/verification/20261225-1154'
const load=async(p,sha)=>{
 const b=readFileSync(p),actual=createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')
 if(actual!==sha)throw Error('pin mismatch '+p)
 return import(pathToFileURL(resolve(p)))
}
const {decode,compareProviders}=await load(verification+'/receipts.mjs','8b9e2848ad9362b43ea54de6433ceaa3c9589939')
const {reconcile}=await load(stage+'/reconcile.mjs','1e5a3ae5d9c996c0b04533df19706e6da0faeb42')
const {addr,hash,receipt}=await load(verification+'/fixture.mjs','a4dc10801012de6c3387878c284c76bc1b6f8be2')
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
import {gzipSync} from 'node:zlib'
const review=createSDK({decode,compareProviders,reconcile})
let checks=0
for(const chain of [56,204])for(const amount of [99,100,101])for(const n of [1,2,3]){
 const r=receipt({logs:[{to:15,amount}]})
 const samples=Array.from({length:n},(_,i)=>({group:'g'+i,receipt:r}))
 const groups=['g0','g1'],bills=[{chain,token:addr(14),to:addr(15),id:'one',units:'100'}]
 const req={chain,tx:hash(5),samples}
 const data={bills,requests:[req],groups}
 const o=review(data)
 assert.equal(o.state,n===2?'rpc_observed':'hold');assert.equal(o.settlement,false);checks+=2
 if(n===2){
 assert.equal(o.classified[0].state,amount===100?'candidate':amount<100?'under':'over');checks++
 for(const requests of [[req,req],[req,{...req,tx:hash(8),samples:samples.map(s=>({...s,receipt:receipt({id:8,block:9})}))}],[]]){
 assert.equal(review({...data,requests}).state,'hold');checks++
 }
 assert.equal(review({...data,bills:[...bills,{...bills[0],id:'two'}]}).classified[0].state,'ambiguous');checks++
 const bad=structuredClone(data);bad.requests[0].samples[1].receipt.blockHash=hash(999)
 assert.equal(review(bad).state,'hold');checks++
 }
}
for(const a of [[],['a'],['a','a'],['a','b','a'],['日本語','😀','日本語'],['__proto__','constructor']]){
 assert.deepEqual(unpack(pack(a)),a);checks++
}
for(const p of [{dict:['a'],refs:[-1]},{dict:[],refs:[0]},{dict:['a'],refs:[0.5]},{dict:['a','a'],refs:[0]},{dict:[3],refs:[]}]){
 assert.throws(()=>unpack(p));checks++
}
let parameterCases=0
for(const chain of [56,204])for(let i=1;i<=50;i++){
 const bills=[{chain,token:addr(14),to:addr(15),id:'A',units:String(i)}]
 const rec=receipt({id:i+100,logs:[{to:15,amount:i}]})
 const req={chain,tx:rec.transactionHash,samples:['a','b'].map(group=>({group,receipt:rec}))}
 const d={bills,requests:[req],groups:['a','b']}
 const variants=[
  [d,'rpc_observed','candidate'],
  [{...d,bills:[{...bills[0],units:String(i+1)}]},'rpc_observed','under'],
  [{...d,bills:[{...bills[0],token:addr(99)}]},'rpc_observed','unmatched'],
  [{...d,bills:[...bills,{...bills[0],id:'B'}]},'rpc_observed','ambiguous'],
  [{...d,requests:[req,req]},'hold',null],
  [{...d,requests:[]},'hold',null],
  [{...d,groups:['a','b','c']},'hold',null],
  [{...d,requests:[{...req,samples:[req.samples[0]]}]},'hold',null],
  [{...d,requests:[{...req,tx:hash(999)}]},'hold',null],
  [{...d,requests:[{...req,chain:1}]},'hold',null]
 ]
 for(const [d,state,classification] of variants){
  const r=review(d)
  assert.equal(r.state,state);assert.equal(r.settlement,false)
  if(classification)assert.equal(r.classified[0]?.state,classification)
  parameterCases++
 }
}
for(const vals of [[],['a'],Array(1000).fill('abc'),Array.from({length:1000},(_,i)=>hash(i)),['日本語','😀']]){
 const c=encode(vals);assert.deepEqual(restore(c),vals)
 assert.ok(Buffer.byteLength(c)<=Buffer.byteLength(JSON.stringify({version:1,kind:'plain',values:vals})))
 checks++
}
console.log(JSON.stringify({parameterCases,caseFamilies:10}))
console.log(JSON.stringify({checks,node:process.version}))
const n=100000
for(const unique of [1,100,10000,100000]){
 const xs=Array.from({length:n},(_,i)=>hash(i%unique))
 const raw=JSON.stringify(xs)
 for(let trial=0;trial<3;trial++){
 const t=performance.now(),p=pack(xs),enc=JSON.stringify(p),mid=performance.now(),back=unpack(JSON.parse(enc)),end=performance.now()
 assert.deepEqual(back,xs)
 console.log(JSON.stringify({n,unique,trial,rawBytes:Buffer.byteLength(raw),packedBytes:Buffer.byteLength(enc),gzipRaw:gzipSync(raw).length,gzipPacked:gzipSync(enc).length,encodeMs:mid-t,decodeMs:end-mid,rss:process.memoryUsage().rss}))
 }
}
