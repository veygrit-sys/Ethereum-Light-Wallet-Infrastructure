// Project the pinned reviewer into exactly the numeric output columns of the kernel.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {detailed} from '../../allfit/compact.mjs'
const scope={asset:'demo',agent:'test',chain:56,version:'v'}
let checked=0,positions=0
for(const [ids,a,cap,single,,expected] of JSON.parse(readFileSync(process.argv[2]+'/cases.json'))){
 if(expected===null)continue
 const p={...scope,recipients:['m'],from:1,until:2,limit:cap,single:String(single),revoked:false}
 const rows=ids.map((id,i)=>({...scope,id:String(id),recipient:'m',units:String(a[i])}))
 const {results}=detailed(p,rows,1)
 assert.equal(results.length,ids.length)
 let left=cap
 for(let i=0;i<ids.length;i++){
  const result=results[i],ok=Number(result.state==='within_declared_budget')
  if(ok)left=result.remaining
  else assert.equal(result.reason,'budget')
  assert.equal(result.action,false)
  assert.deepEqual([left,ok],expected[i])
  positions++
 }
 checked++
}
assert.ok(checked>0 && positions>0)
console.log(JSON.stringify({checked,positions}))
