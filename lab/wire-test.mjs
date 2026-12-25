import {review} from '../bnb-integration/grants-bg200/grant200/verify78/allfit/round-20261225-1354/review.mjs'
import {fastJSON} from './stream.mjs'
import assert from 'node:assert/strict'
import model from '../reviewer/reference.js'
let cases=0,hits=0
function check(text,fast=false){
 let used=false
 function capture(f){
  try{return ['ok',f()]}catch(e){return ['error',e.name]}
 }
 const a=capture(()=>fastJSON(text,(...args)=>{used=true;return review(...args)}))
 const b=capture(()=>{const {p,rows}=JSON.parse(text);return JSON.stringify(review(p,rows,0))})
 assert.deepEqual(a,b)
 if(!used&&a[0]==='ok')hits++
 if(fast)assert(!used&&a[0]==='ok')
 cases++
}
for(const n of [2,9,10,11,101,1000,10000])for(const k of ['unit','varied']){
 const batch=model.fixture(56,k,n)
 check(JSON.stringify(batch),true)
 check(JSON.stringify(batch,null,2))
 for(const f of ['late','wrong','duplicate','half'])check(JSON.stringify(model.fixture(56,k,n,'decimal',f)))
}
const base=JSON.stringify(model.fixture(56,'varied',3))
for(let i=0;i<base.length;i++){
 check(base.slice(0,i))
 check(base.slice(0,i)+base.slice(i+1))
 check(base.slice(0,i)+'0'+base.slice(i+1))
 check(base.slice(0,i)+'"'+base.slice(i+1))
}
for(const suffix of [' \\n','x','{}',']','\n'])check(base+suffix)
for(const limit of ['','-1','00','0','3','4294967296','9999999999','10000000000','1.5','1e3'])check(base.replaceAll('"132"','"'+limit+'"'))
for(const u of ['','0','01','-1','98','1.0','0.1','100','0x5','1e1','9','97','99999999999999999999999'])check(base.replace('"units":"1"','"units":"'+u+'"'))
console.log({cases,canonicalSuccesses:hits,disagreements:0})
