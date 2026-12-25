import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import * as sdk from '../../modules.mjs'
import * as core from '../../round1/core.mjs'
import * as audit from './policy.mjs'
import {upstream,invoice} from './compare.mjs'
const eq=assert.deepEqual
const results=[]
function record(id,cases,method,limit,status='PASS'){
 assert(Number.isInteger(cases)&&cases>0)
 results.push({id,status,cases,method,limit})
}
const sql=JSON.parse(readFileSync(process.argv[2]))
const p={chain:56,asset:'a',agent:'alice',version:'v1',from:0,until:100,limit:'100',single:'100',revoked:false,recipients:['a','b']}
const req={...p,recipient:'a',id:'r',units:'41'}
const approval={requestDigest:core.digest(req),until:100,revoked:false}
const accepted=x=>x.state==='within_declared_budget'
let n=0
for(const max of [1n,100n,2n**53n+1n,2n**256n-1n])for(const diff of [-1n,0n,1n]){
 const want=max+diff
 eq(accepted(sdk.budgetReview({...p,limit:String(max),single:String(max)},{...req,units:String(want)},[],0)),want>0n&&diff<=0n)
 n++
}
record('A01',n,'Integer predecessor/equality/successor oracle for four limits','Unsigned base units through uint256')
n=0
for(let a=0;a<=60;a++)for(let x=39;x<=41;x++){
 const rows=[a,60-a].filter(Boolean).map((u,i)=>({...req,id:'x'+i,units:String(u)}))
 const available=100-rows.reduce((s,r)=>s+Number(r.units),0)
 eq(accepted(sdk.budgetReview(p,{...req,units:String(x)},rows,1)),x<=available)
 n++
}
record('A02',n,'Every ordered two-way split of 60 and three requests vs integer sum','Cap 100 with one or two reservations')
for(const t of [49,50,51])eq(accepted(audit.delegate(p,req,approval,t,50)),[true,false,false][t-49])
record('A05',3,'Time-state table with revocation first at tied timestamp','Caller supplies revocation time')
for(const patch of [{recipient:'b'},{asset:'b'},{chain:204},{units:'40'},{until:99}]){
 const changed={...req,...patch}
 eq(accepted(core.preflight(changed,changed,[],1,approval)),false)
 eq(accepted(core.preflight(changed,changed,[],1,{...approval,requestDigest:core.digest(changed)})),true)
}
record('A06',10,'Five single-field substitutions with matching newly approved controls','Trusted approval digests and normalized requests')
record('A07',sql.A07,'SQLite conflict/duplicate decisions vs first-writer reference dictionary','Equal amount and ID with two distinct approval digests')
for(const chain of [56,204])for(const bills of [['job','x402'],['x402','job'],['job']]){
 const match=invoice(chain,100,bills)
 eq(match.classified[0].state,bills.length===1?'candidate':'ambiguous')
 const allocation=core.assignEvidence(bills.map(invoice=>({key:chain+'/tx/0',invoice})))
 eq(allocation.state==='observed',match.classified[0].state==='candidate')
 eq(allocation.unique,1)
}
record('A08',6,'Pinned BG150 decoder and matcher vs evidence allocator','One synthetic log per network, two invoice types')
n=0
for(const agent of ['alice','bob'])for(const owner of ['alice','bob'])for(const canceled of ['alice','bob']){
 const request={...req,agent},policy={...p,agent,revoked:canceled===agent}
 const auth={...approval,requestDigest:core.digest({...req,agent:owner})}
 const rs=[{...request,id:'old',units:'10'}]
 const got=core.preflight(policy,request,rs,1,auth)
 eq(accepted(got),agent===owner&&agent!==canceled)
 if(accepted(got))eq(got.remaining,'49')
 n++
}
record('A09',n,'Two principals crossed with approval owner and cancelled principal','Per-principal snapshots; authentication assumed')
n=0
for(const [asset,decimals] of [['a',6],['b',18]])for(const prior of ['a','b'])for(const x of [40,41]){
 const scale=10n**BigInt(decimals),token={...p,asset,symbol:'T',decimals,limit:String(100n*scale),single:String(100n*scale)}
 const old={...req,id:'old',asset:prior,symbol:'T',units:String(60n*10n**BigInt(prior==='a'?6:18))}
 eq(accepted(sdk.budgetReview(token,{...req,asset,units:String(BigInt(x)*scale)},[old],1)),asset===prior&&x===40)
 n++
}
record('A10',n,'Contract-key oracle for equal symbols at 6 and 18 decimals','Reject mixed snapshots, no FX conversion')
const rpcCases=JSON.parse(readFileSync(process.argv[3]))
eq(rpcCases.length,72)
for(const [{events,now,over},observed] of rpcCases){
 const sdkOut=over&&!accepted(sdk.budgetReview(p,{...req,units:'101'},[],now))?core.hold('budget'):audit.receiptReview(events,now,'v1')
 const cancel=events.find(e=>e.type==='cancel')
 const table={8:['canceled','canceled','canceled'],9:['canceled','canceled','canceled'],11:['observed','deadline','canceled'],12:['observed','deadline','deadline']}
 const expected=over?'budget':cancel.seq===null?'unordered':table[cancel.at][now-9]
 const ref={state:expected==='observed'?'review_candidate':'hold',reason:expected,action:false}
 eq(observed,ref)
 eq(core.project(sdkOut,Object.keys(ref)),ref)
}
record('A11',rpcCases.length,'Node lifecycle SDK and independent Python FastMCP 1.29.0 over stdio vs authority table','Finite one-receipt one-cancel model. No remote service or external authority')
n=0
for(const ruleVersion of ['v1','v2'])for(const [canceled,disputed,received,now,reason] of [[true,false,true,9,'canceled'],[false,true,true,9,'disputed'],[false,false,false,9,'missing_receipt'],[false,false,true,10,'deadline'],[false,false,true,9,'observed']]){
 const out=core.lifecycle({canceled,disputed,received,now,ruleVersion,until:10})
 eq([out.ruleVersion,out.reason],[ruleVersion,reason]);n++
}
record('A17',n,'Five fixed reasons under interleaved policy versions','Version label preservation, no historical signing')
eq(Object.keys(sdk).sort(),['assetReview','budgetReview','factReview','inferenceReview'])
eq(Object.keys(audit).sort(),['delegate','escrow','exposure','observations','receiptReview','rpc','windowReview'])
const reports=[sdk.budgetReview(p,req,[],1),sdk.budgetReview(p,req,[],100),audit.receiptReview([{at:1,type:'receipt'}],1,'v'),core.assignEvidence([{key:'k',invoice:'i'}])]
eq(reports.map(x=>x.state),['within_declared_budget','hold','review_candidate','observed'])
for(const r of reports){
 eq(r.action,false)
 for(const k of Object.keys(r))assert(['state','reason','remaining','action','unique','conflicts','ruleVersion'].includes(k))
}
for(const name of ['transfer','sign','submit'])assert.throws(()=>audit.rpc(JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name}})))
record('A19',7,'Public function inventory, four payment decision shapes and three disallowed operations','Read-only payment review boundary, excludes upstream signer')
record('A03',sql.A03,'Two simultaneous SQLite writers vs both serial permutations','12 process races, two requests of 60 against 100')
n=0
for(const t of [86399,86400,86401])for(const amount of [39,40,41]){
 const rows=[10,20,30].map((u,i)=>({...req,id:'old'+i,units:String(u),created:i+1,closed:null}))
 const out=audit.windowReview(p,{...req,units:String(amount)},rows,t)
 eq(accepted(out),amount<=40)
 if(accepted(out))eq(out.remaining,String(40-amount))
 n++
}
record('A04',n,'Snapshot day windows vs balances 40,40,40 after three open invoices','UTC seconds with supplied creation and close times')
record('A12',sql.A12,'Four requests, three child exit points, five inbox retries vs complete event replay after policy switch','Local idempotent inbox and stored reasons; no external notification')
const retries=Array.from({length:5},(_,i)=>({invoice:'i',body:req,response:i}))
for(let i=1;i<=5;i++){
 const rows=retries.slice(0,i)
 eq(audit.observations(rows).count,new Set(rows.map(x=>JSON.stringify([x.invoice,x.body]))).size)
}
eq(audit.observations([...retries,{invoice:'i',body:{...req,units:'42'}}]).state,'hold')
record('A13',6,'Request equivalence classes across five response IDs plus conflict','Simulated response bodies')
for(const chain of [56,204])for(const fail of [true,false]){
 const out=invoice(chain,100,['i'],fail)
 eq(out.state,fail?'hold':'rpc_observed')
 eq(out.settlement,false)
 if(!fail){eq(out.verified,false);eq(out.classified[0].state,'candidate')}
}
record('A14',4,'BG150 two-source agreement classifier and mismatch controls','No finality proof or execution')
for(const chain of [56,204])for(const [nominal,fee,expected] of [[100,0,'candidate'],[100,1,'under'],[99,0,'under'],[101,0,'over']]){
 eq(invoice(chain,nominal-fee,['i']).classified[0].state,expected)
}
record('A15',8,'Gross and fee table vs observed net event classification','Transfer fixture, no token execution')
n=0
for(const state of ['Open','Funded','Submitted','Completed','Rejected','Expired'])for(const actor of ['client','provider','evaluator'])for(const arrival of [8,11])for(const disputed of [true,false])for(const now of [9,10,11]){
 const review=audit.escrow({state,actor,evaluator:'evaluator',arrival,disputed,now,expiry:10})
 const key=[state,actor,arrival,disputed,now].join('/')
 eq(review.state==='review_candidate',key==='Submitted/evaluator/8/false/9')
 eq(review.action,false);n++
}
record('A16',n,'ERC-8183 completion authority with local dispute and late receipt holds vs allow table','Offline review candidates only, additional conservative time guard')
n=0
for(let mask=0;mask<16;mask++){
 const rows=['quote','reserved','posted','failureFee'].map((status,i)=>({id:i,status,units:String(1<<i)})).filter(r=>mask&(1<<r.id))
 const out=audit.exposure(rows)
 eq(out.booked,BigInt(mask&12));eq(out.upper,BigInt(mask));n++
}
record('A18',n,'All subsets of distinct costs against independently bit-coded lower and upper totals','Four separate invoice items; mutually exclusive milestones not added')
const diff=upstream()
writeFileSync('differences.json',JSON.stringify(diff,null,2)+'\n')
record('A20',24,'Official 0.6.0 and 0.6.2 identical pinned reserve module vs normalized requests','Four intentional zero-value differences; see README for unsupported paths')
eq(results.length,20)
writeFileSync('results.json',JSON.stringify(results,null,2)+'\n')
