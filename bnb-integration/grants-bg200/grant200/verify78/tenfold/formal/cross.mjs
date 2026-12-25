import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
for(const [path,sha] of [
 ['../../allfit/compact.mjs','0368bcc236c68116c7dd43ff01785b6fad0cc6a4'],
 ['../../performance/optimized.mjs','23e8da3c7af8a40729b3f2c0b04cf9c76cae9a57'],
 ['../../../round1/core.mjs','b74fda5bea8e5feae76ed6cd8cb35da81f567c0f'],
 ['../../../modules.mjs','68e79faed2f35eee28ed1fb310569eb981f3d933']
]){
 const bytes=readFileSync(new URL(path,import.meta.url))
 assert.equal(createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex'),sha,path)
}
const {detailed:prior}=await import('../../allfit/compact.mjs')
import {spawnSync} from 'node:child_process'
const {review,detailed}=await import('../sdk.mjs')
const inputs=[]
function add(b,s,xs){inputs.push([b,s,...xs].map(String))}
function words(b,s,xs){
 add(b,s,xs)
 if(xs.length<3)for(let i=0;i<=4;i++)words(b,s,[...xs,i])
}
for(let b=0;b<=8;b++)for(let s=1;s<=4;s++)words(b,s,[])
for(const n of [63,64,65,129]){
 add(999,7,Array(n).fill(3))
 add(999,7,Array.from({length:n},(_,i)=>i%7+1))
}
for(const bits of [32n,53n,64n,256n]){
 const k=(1n<<bits)-1n
 add(k,k,[k-1n,2,1])
 add(k,k,[1,k-1n])
}
const result=spawnSync(process.env.LEAN,['-j2','--run','History.lean'],{
 input:inputs.map(i=>i.join(' ')).join('\n')+'\n',encoding:'utf8'})
assert.equal(result.status,0,result.stderr)
const log=readFileSync('axioms.txt','utf8')
assert.ok(result.stdout.startsWith(log))
const output=result.stdout.slice(log.length).trim().split('\n')
assert.equal(output.length,inputs.length)
let positions=0
for(const [j,[limit,single,...xs]] of inputs.entries()){
 const p={chain:56,asset:'t',agent:'x',version:'v',from:1,until:8,revoked:false,recipients:['m'],limit,single}
 const rows=xs.map((units,i)=>({chain:56,asset:'t',agent:'x',version:'v',id:String(i),units,recipient:'m'}))
 const h=review(p,rows,1),ref=prior(p,rows,1)
 assert.deepEqual(h.materialize(),ref)
 assert.deepEqual(detailed(p,rows,1),ref)
 let left=limit
 const history=ref.results.map((r,i)=>{
   positions++
   assert.deepEqual(h.at(i),r)
   assert.equal(r.action,false)
   if(r.state==='hold'){assert.equal(r.reason,'budget');return '0'+left}
   assert.equal(r.state,'within_declared_budget')
   left=r.remaining
   return '1'+left
 })
 assert.equal([...history,left].join(','),output[j],inputs[j].join(' '))
}
console.log('Lean scalar vs prior, detailed, review.materialize, review.at:',inputs.length,'batches,',positions,'positions')
export {inputs,output}
