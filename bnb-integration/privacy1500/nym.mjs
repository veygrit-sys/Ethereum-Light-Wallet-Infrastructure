import assert from 'node:assert/strict'
import {createReader,networks} from '../sdk.ts'
const chains=['bsc','bsc-testnet','opbnb','opbnb-testnet']
const ops=[r=>r.read('eth_blockNumber'),r=>r.read('eth_getBlockByNumber',['latest',false]),r=>r.observe('0x'+'00'.repeat(20))]
const traces=[]
let faults=0
for(const chain of chains)for(const [op,run] of ops.entries()){
 const calls=[]
 const fake=async body=>{
   const {method,id}=JSON.parse(body)
   calls.push(method)
   const result=method==='eth_chainId'?'0x'+networks[chain].chainId.toString(16):method==='eth_getBlockByNumber'?{number:'0x1',hash:'0x'+'11'.repeat(32),stateRoot:'0x'+'22'.repeat(32)}:'0x1'
   return JSON.stringify({jsonrpc:'2.0',id,result})
 }
 const val=await run(createReader(chain,fake))
 if(op===2)assert.equal(val.verifiedBalance,null)
 const seq=calls.slice()
 assert.equal(seq.length,[2,2,5][op])
 traces.push({chain,op,seq})
 for(let cut=0;cut<seq.length;cut++){
   let seen=0
   await assert.rejects(run(createReader(chain,async b=>{
     if(seen++===cut)throw Error('proxy unavailable')
     return fake(b)
   })),/proxy unavailable/)
   assert.equal(seen,cut+1);faults++
 }
}
// Observer sees only counts per episode. Uniform independent action labels.
// Pad after completion to the smallest permitted bucket. No actual cover traffic.
const costs=traces.slice(0,3).map(t=>t.seq.length)
const rows=[]
for(const buckets of [[2,5],[3,5],[4,5],[5]]){
 const counts=costs.map(n=>buckets.find(b=>b>=n))
 const freq=counts.map(n=>counts.filter(x=>x===n).length)
 const bits=-freq.reduce((s,n)=>s+Math.log2(n/3)/3,0)
 rows.push({buckets,counts,bits:bits||0,extra:counts.reduce((s,n)=>s+n,0)-9})
}
assert.equal(rows[3].extra,6);assert.equal(rows[3].bits,0)
assert.ok(rows[0].bits>0.918 && rows[0].bits<0.919)
// Optional dummy budget. For each short flow, independently choose 2 or 5.
// Enumerate all 101 x 101 probabilities, not arbitrary scheduling policies.
function H(p){return p===0||p===1?0:-p*Math.log2(p)-(1-p)*Math.log2(1-p)}
const frontier=[]
for(const budget of [0,0.5,1,1.5,2]){
 let best={bits:Infinity}
 for(let a=0;a<=100;a++)for(let b=0;b<=100;b++){
  if(a+b>100*budget)continue
  const p=a/100,q=b/100
  const bits=H((1+p+q)/3)-(H(p)+H(q))/3
  if(bits<best.bits)best={budget,p,q,bits,meanCalls:3+p+q}
 }
 assert.equal(best.p,budget/2);assert.equal(best.q,budget/2)
 frontier.push(best)
}
assert.equal(frontier.at(-1).bits,0)
console.log(JSON.stringify({scope:'synthetic SDK only; no network',faults,traces,rows,frontier},null,2))
