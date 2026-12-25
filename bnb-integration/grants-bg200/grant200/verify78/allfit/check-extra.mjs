import {compact,detailed} from './compact.mjs'
import {optimized} from '../performance/optimized.mjs'
import assert from 'node:assert/strict'
const q={chain:56,agent:'a',asset:'t',version:'1',single:'97',limit:'9700000',recipients:['a'],from:0,until:3,revoked:false}
const mk=(id,i)=>({chain:56,agent:'a',asset:'t',version:'1',recipient:'a',units:String(1+i*43%97),id})
let positions=0,batches=0
function check(rows,p=q){
 const base=optimized(p,rows,1)
 const d=detailed(p,rows,1)
 const c=compact(p,rows,1)
 assert.deepEqual(d,base)
 let left=p.limit
 for(let i=0;i<rows.length;i++){
  const y=base.results[i]
  const ok=y.state==='within_declared_budget'
  assert.equal(c.verdicts[i],Number(ok))
  assert.equal(c.reasons[i],ok?0:['','replay','scope_or_expiry','policy','budget'].indexOf(y.reason))
  if(ok)left=y.remaining
 }
 assert.equal(left,c.remaining)
 assert.equal(c.action,false)
 assert.notEqual(d.reserved,rows)
 positions+=rows.length;batches++
}
for(const prefix of ['','invoice-','受付','𠮟']){
 const rows=Array.from({length:100000},(_,i)=>mk(prefix+i,i))
 check(rows);check(rows.map(r=>({...r,units:'1'})))
 const first=rows.slice(0,1000)
 for(const ids of [[prefix+'1000',prefix+'1001'],['','y'],['5','6'],['0',prefix+'000'],['000','000'],[prefix+'999',prefix+'999'],[prefix+'001',prefix+'001']]){
  check([...first,...ids.map(mk)])
 }
 for(const patch of [{units:'98'},{units:'001'},{id:null},{id:'\n'},{units:'9007199254740991'},{recipient:'other'},{chain:204},{id:prefix+'3'}]){
  check([...first,{...rows[1000],...patch}])
 }
 check(first,{...q,limit:'48500'})
 check(first,{...q,limit:'100'})
}
console.log(JSON.stringify({batches,positions,mismatches:0}))
