import {budgetReview,inferenceReview,assetReview,factReview} from './modules.mjs'
import assert from 'node:assert/strict'
const counts={A:0,B:0,C:0,D:0}
function test(k,result,expected){
 assert.equal(result.state,expected);assert.equal(result.action,false);counts[k]++
}
for(const chain of [56,204])for(let i=1;i<=25;i++){
 const p={chain,asset:'token',agent:'agent',version:'v1',from:0,until:100,revoked:false,limit:String(i*2),single:String(i),recipients:['merchant']}
 const r={...p,id:'r',recipient:'merchant',units:String(i)}
 const reservation={...r,id:'previous'}
 test('A',budgetReview(p,r,[reservation],99),'within_declared_budget')
 test('A',budgetReview(p,r,[{...reservation,units:String(i+1)}],99),'hold')
 test('A',budgetReview(p,r,[r],99),'hold')
 test('A',budgetReview(p,r,[reservation,reservation],99),'hold')
 test('A',budgetReview(p,r,[],100),'hold')
 test('A',budgetReview({...p,revoked:true},r,[],99),'hold')
 test('A',budgetReview(p,{...r,asset:'other'},[],99),'hold')
 test('A',budgetReview(p,{...r,recipient:'other'},[],99),'hold')
 const e={chain,model:'m',preprocess:'p',input:'i'+i,output:'o',nonce:'n'+i,version:'v1'}
 const proof={...e,issued:10,until:20,kind:'tee+zk',verified:true}
 const b=inferenceReview(e,proof,19)
 test('B',b,'metadata_match');assert.equal(b.cryptographicVerification,false)
 for(const k of ['model','preprocess','input','output','nonce','version'])test('B',inferenceReview(e,{...proof,[k]:'other'},19),'hold')
 test('B',inferenceReview(e,proof,20),'hold')
 const s={chain,asset:'token',version:'v1',maxAge:10}
 const x={...s,known:10,validUntil:40,eligible:true,revoked:false,units:String(i*7),numerator:'3',denominator:'5',priceAt:10}
 const c=assetReview(s,x,20)
 test('C',c,'snapshot_matches_declared_rule');assert.equal(c.legalCompliance,false);assert.equal(c.floorValue,String(Math.floor(i*21/5)));assert.equal(c.remainder,String(i*21%5))
 for(const delta of [{eligible:false},{revoked:true},{known:21},{validUntil:20},{priceAt:9},{denominator:'0'},{asset:'other'}])test('C',assetReview(s,{...x,...delta},20),'hold')
 const a={root:'r1',claim:'public-event-'+chain+'-'+i,known:4,effective:3,value:true},z={...a,root:'r2'}
 const claim=a.claim
 test('D',factReview([a,z],claim,4),'declared_evidence_agrees')
 test('D',factReview([a,a],claim,4),'hold')
 test('D',factReview([a,{...z,value:false}],claim,4),'hold')
 test('D',factReview([a,z,{...a,known:5,value:false}],claim,4),'declared_evidence_agrees')
 test('D',factReview([a,z,{...a,known:5,value:false}],claim,5),'hold')
 test('D',factReview([a,z,{...a,value:false}],claim,4),'hold')
 test('D',factReview([z,a,{...a,known:5,value:false}],claim,4),'declared_evidence_agrees')
 test('D',factReview([a,z],claim,3),'hold')
}
console.log(JSON.stringify({counts,total:Object.values(counts).reduce((a,b)=>a+b,0),node:process.version}))
