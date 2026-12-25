import assert from 'node:assert/strict'
import {readFileSync,mkdtempSync,writeFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {spawnSync} from 'node:child_process'
import {createHash} from 'node:crypto'
const files={
 'tenfold/sdk.mjs':'55a42869bf8b619987ef4fd3de33de99cdde7fd2',
 'allfit/compact.mjs':'0368bcc236c68116c7dd43ff01785b6fad0cc6a4',
 'performance/optimized.mjs':'23e8da3c7af8a40729b3f2c0b04cf9c76cae9a57',
 '../modules.mjs':'68e79faed2f35eee28ed1fb310569eb981f3d933',
 '../round1/core.mjs':'b74fda5bea8e5feae76ed6cd8cb35da81f567c0f'
}
for(const [file,hash] of Object.entries(files)){
 const b=readFileSync('../../'+file)
 assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),hash)
}
const {detailed}=await import('../../tenfold/sdk.mjs')
const rowsOf=(limit,single,requests)=>({limit:String(limit),single:String(single),requests})
const cases=[]
const samples=[[10,2,1,1,1],[10,9,2,1,1],[10,1,1,1,1],[10,1,2,0,1],
 [10,2,1,1,0],[5,2,0,1,1],[998,9,3,1,1],[5,9,1,1,1]]
for(const t of [0,1,2,3,6]){
 cases.push(rowsOf(t,2,[]))
 for(const x of samples){
  cases.push(rowsOf(t,2,[x]))
  for(const y of samples)cases.push(rowsOf(t,2,[x,y]))
 }
}
// Cyclic steps force repeated IDs, unordered gaps, and two permitted recipients.
for(let k=0;k<20;k++){
 const requests=Array.from({length:113+k},(_,i)=>[
   500001+37*((43*i)%79),i%11===1?1:i%2?2:9,1+(i*19+k)%41,
   Number(i%17!==1),Number(i%13!==1)])
 cases.push(rowsOf(240+103*k,11+k,requests))
}
for(const bits of [32,53,60,64,128,192,255,256]){
 const top=(1n<<BigInt(bits))-1n
 for(const v of [top-1n,top]){
  cases.push(rowsOf(v,v,[[400,2,v-5n,1,1],[5,9,v,1,1],[5,9,4,1,1],[123,9,1,1,1],[5,1,v,0,1]]))
  cases.push(rowsOf(v,v-1n,[[400,9,v,1,1],[400,2,v-1n,1,1],[5,9,1,1,1]]))
 }
}
for(let k=1;k<=77;k++){
 const m=10n**BigInt(k)
 cases.push(rowsOf(m,m,[[100,9,1,1,1],[77,2,m-1n,1,1],[100,1,1,0,0]]))
}
const data=cases.map(q=>[q.limit,q.single,...q.requests.flat()].join(' ')).join('\n')+'\n'
const lean=spawnSync(process.env.LEAN,['-j2','--run','Review.lean'],{input:data,encoding:'utf8'})
assert.equal(lean.status,0,lean.stderr)
const prefix=readFileSync('axioms.txt','utf8')
assert(lean.stdout.startsWith(prefix))
const lines=lean.stdout.slice(prefix.length).trim().split('\n')
assert.equal(lines.length,cases.length)
const dir=mkdtempSync(join(tmpdir(),'wide-history-'))
const src=join(dir,'input.json'),dst=join(dir,'output.json')
const counts=[0,0,0,0,0], reasons=['','replay','scope_or_expiry','policy','budget']
let positions=0,cpp=0
try{
 for(const [j,{limit,single,requests}] of cases.entries()){
  const p={chain:56,asset:'0x'+'1'.repeat(40),agent:'a',version:'v1',from:0,until:100,revoked:false,limit,single,recipients:['m','x']}
  const rows=requests.map(([id,to,u,scope,valid])=>({
    chain:scope?56:204,asset:p.asset,agent:p.agent,version:p.version,recipient:to===2?'m':to===9?'x':'z',
    id:String(id),units:valid?String(u):'01'}))
  const {results,reserved}=detailed(p,rows,0)
  let left=limit
  const history=results.map(r=>{
   const code=r.state==='within_declared_budget'?0:reasons.indexOf(r.reason)
   assert(code>=0&&r.action===false)
   if(!code)left=r.remaining
   counts[code]++
   return String(code)+':'+left
  })
  assert.equal(history.concat(left).join(','),lines[j])
  assert.deepEqual(rows.filter((r,i)=>history[i].startsWith('0:')),reserved)
  positions+=rows.length
  if(process.env.REVIEW){
   writeFileSync(src,JSON.stringify({p,rows}))
   rmSync(dst,{force:true})
   const result=spawnSync(process.env.REVIEW,[src,dst],{encoding:'utf8'})
   assert.equal(result.status,0,'C++ batch '+j+' '+result.stderr)
   assert.equal(readFileSync(dst,'utf8'),JSON.stringify({results,reserved}),'C++ batch '+j)
   cpp++
  }
 }
}finally{rmSync(dir,{recursive:true,force:true})}
assert(counts.every(n=>n>0))
console.log(JSON.stringify({batches:cases.length,positions,acceptReplayScopePolicyBudget:counts,cpp,mismatches:0}))
