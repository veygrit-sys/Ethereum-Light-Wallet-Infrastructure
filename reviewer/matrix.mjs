import {review} from '../bnb-integration/grants-bg200/grant200/verify78/allfit/round-20261225-1354/review.mjs'
import model from './reference.js'
import assert from 'node:assert/strict'
const {fixture,reference,compare}=model
const edits = {
 duplicate:r=>r.id='0', expiredVersion:r=>r.version='v0', scope:r=>r.chain=1,
 asset:r=>r.asset='other', agent:r=>r.agent='other', recipient:r=>r.recipient='other',
 emptyId:r=>r.id='', longId:r=>r.id='x'.repeat(257),
 zero:r=>r.units='0', leading:r=>r.units='01', negative:r=>r.units='-2',
 overSingle:r=>r.units='98', overflow:r=>r.units=String(2n**256n), fraction:r=>r.units='1.0'
}
let cases=0
for(const [name,edit] of Object.entries(edits))for(const index of [1,9,100,500,999]){
 const {p,rows}=fixture(56,'varied',1000)
 edit(rows[index])
 const b=review(p,rows,0)
 compare(reference(p,rows),b)
 assert.equal(b.results[index].state,'hold')
 assert.equal(b.reserved.length,999)
 console.log('P1',name,index,b.results[index].reason,'PASS')
 cases++
}
assert.equal(cases,70)
