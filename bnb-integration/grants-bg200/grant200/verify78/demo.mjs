import {optimized} from './performance/optimized.mjs'
import {assignEvidence, lifecycle} from '../round1/core.mjs'
import assert from 'node:assert/strict'
const results=[]
for(const chain of [56,204]){
 const p={chain,asset:'0x'+'1'.repeat(40),agent:'merchant-bot',version:'1',limit:'100',single:'100',recipients:['shop'],revoked:false,from:0,until:100}
 const orders=[['X','60'],['X','60'],['Y','41'],['Z','40']].map(([id,units])=>({...p,id,units,recipient:'shop'}))
 const q=optimized(p,orders,20).results
 assert.deepEqual(q.map(x=>x.reason??x.remaining),['40','replay','budget','0'])
 const key=chain+':0x'+'a'.repeat(64)+':0'
 const clash=assignEvidence([{key,invoice:'X'},{key,invoice:'Z'}])
 const dispute=lifecycle({received:true,canceled:false,disputed:true,now:20,until:100,ruleVersion:'1'})
 assert.equal(clash.state,'hold');assert.equal(dispute.state,'hold')
 assert([...q,clash,dispute].every(x=>x.action===false))
 results.push({chain,orders:q,conflictingLog:clash,disputed:dispute,finality:'unknown',action:false})
}
console.log(JSON.stringify(results,null,2))
