import {review} from '../bnb-integration/grants-bg200/grant200/verify78/allfit/round-20261225-1354/review.mjs'
import model from './reference.js'
import assert from 'node:assert/strict'
const {fixture,reference,compare}=model
let batches=0,total=0
function verify(p,rows){
 const a=reference(p,rows), b=review(p,rows,0)
 compare(a,b)
 assert.deepEqual(a,b)
 batches++
 total+=rows.length
 return b
}
for(const chain of [56,204])for(const kind of ['unit','varied'])for(const n of [2,9,100,1000,10000,100000])
for(const ids of ['decimal','opaque'])for(const fault of ['all','late','half','wrong','duplicate']){
 const {p,rows}=fixture(chain,kind,n,ids,fault)
 const b=verify(p,rows)
 if(fault==='all')assert.equal(b.reserved.length,n)
 if(fault==='late')assert.equal(b.reserved.length,n-1)
}
for(const value of ['','-1','01','00','0','1.1','98','999999999999999999999999',String(2n**256n)]){
 const {p,rows}=fixture(56,'unit',3)
 rows[0].units=value
 verify(p,rows)
}
for(const key of ['agent','version','recipient','asset','id']){
 const {p,rows}=fixture(204,'unit',3)
 rows[1][key]=''
 verify(p,rows)
}
const {p,rows}=fixture(56,'unit',4)
for(const delta of [{revoked:true},{chain:1},{limit:'-1'},{limit:String(2n**256n)},{until:0}])assert.throws(()=>review({...p,...delta},rows,0))
const a=reference(p,rows),bad=review(p,rows,0)
bad.results[0].remaining='77'
assert.throws(()=>compare(a,bad))
assert.throws(()=>fixture(56,'unit',2,'decimal','all',[1,98]))
console.log(JSON.stringify({batches,total,invalidPolicies:5,tamperDetected:true,mismatches:0}))
