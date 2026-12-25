import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {digest,withReceipt} from './core.mjs'
const stage=process.env.STAGE1_DIR||'../../stage1'
const verification=process.env.RECEIPT_DIR||stage+'/verification/20261225-1154'
const grant150=process.env.G150_DIR||'../../grant150'
async function load(p,sha){
 const b=readFileSync(p);assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),sha)
 return import(pathToFileURL(resolve(p)))
}
const {decode,compareProviders}=await load(verification+'/receipts.mjs','8b9e2848ad9362b43ea54de6433ceaa3c9589939')
const {reconcile}=await load(stage+'/reconcile.mjs','1e5a3ae5d9c996c0b04533df19706e6da0faeb42')
const {addr,hash,receipt}=await load(verification+'/fixture.mjs','a4dc10801012de6c3387878c284c76bc1b6f8be2')
const {createSDK}=await load(grant150+'/sdk.mjs',process.env.G150_SHA||'e31a4365802cf7247d10882fd1a7d18d776b3cfc')
const review=createSDK({decode,compareProviders,reconcile})
let count=0
for(const chain of [56,204])for(let i=1;i<=10;i++){
 const p={chain,asset:addr(14),agent:'a',version:'v',from:0,until:20,revoked:false,limit:String(i),single:String(i),recipients:['merchant']}
 const r={...p,id:'r',recipient:'merchant',units:String(i)}
 const e={chain,model:'m',preprocess:'p',input:'i',output:'o',nonce:'n',version:'v'}
 const fact={root:'x',claim:'public fact',known:1,effective:1,value:true}
 const packet={now:10,agent:{policy:p,request:r,reservations:[],approval:{requestDigest:digest(r),until:20,revoked:false},usedIds:[]},inference:{expected:e,evidence:{...e,kind:'tee',issued:1,until:20,verifierVersion:'v'},allowed:['v'],usedNonces:[]},asset:{scope:{chain,asset:addr(14),version:'v',maxAge:10},record:{chain,asset:addr(14),version:'v',known:1,priceAt:1,validUntil:20,eligible:true,revoked:false,units:String(i),numerator:'3',denominator:'5'}},fact:{records:[fact,{...fact,root:'y'}],claim:fact.claim}}
 const bill={id:'bill',chain,token:addr(14),to:addr(15),units:String(i)}
 const rec=receipt({id:i,logs:[{to:15,amount:i}]})
 const req={bills:[bill],groups:['a','b'],requests:[{chain,tx:hash(i),samples:['a','b'].map(group=>({group,receipt:rec}))}]}
 const out=withReceipt(packet,req,review)
 assert.equal(out.state,'separate_observations');assert.equal(out.attributionVerified,false);assert.equal(out.action,false);count++
 assert.equal(withReceipt(packet,{...req,groups:['a','b','c']},review).state,'hold');count++
 assert.equal(withReceipt({...packet,fact:{...packet.fact,records:[]}},req,review).state,'hold');count++
}
console.log(JSON.stringify({count,scope:'synthetic pinned BG150 receipt adapter; cross-domain relationship unverified'}))
