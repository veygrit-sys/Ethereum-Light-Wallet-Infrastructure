import {review} from '../bnb-integration/grants-bg200/grant200/verify78/allfit/round-20261225-1354/review.mjs'
import {fastJSON} from './json.mjs'
import model from '../reviewer/reference.js'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
let cases=0
for(const id of ['decimal','opaque'])for(const chain of [56,204])for(const kind of ['unit','varied'])
for(const n of [2,100,10000])for(const fault of ['all','late','half','wrong','duplicate']){
 const input=model.fixture(chain,kind,n,id,fault)
 function check(){
  const raw=JSON.stringify(input)
  const a=fastJSON(raw,review)
  assert.equal(a,JSON.stringify(model.reference(input.p,input.rows)))
  cases++
 }
 check()
 input.rows[0].extra='quoted " field'
 check()
}
const privacy=vm.runInNewContext(fs.readFileSync(new URL('./privacy.js',import.meta.url),'utf8')+';privacy')
let count=0
for(const n of [1,2,4,8,12,32,64,256])for(const e of [0,0.001,0.01,0.5,1]){
 const q=privacy(.2,.45,n,e)
 assert(q.tv<=e+1e-12)
 if(n<=12){
  let sum=0
  for(let i=0;i<2**n;i++){
   const k=i.toString(2).split('1').length-1
   const mass=p=>p**k*(1-p)**(n-k)
   sum+=Math.abs(mass(.8*(1-q.cover))-mass(.55*(1-q.cover)))
  }
  assert(Math.abs(sum/2-q.tv)<1e-10)
  count++
 }
}
console.log(cases,'exact JSON cases, 40 privacy budgets and',count,'full transcript enumerations passed')
