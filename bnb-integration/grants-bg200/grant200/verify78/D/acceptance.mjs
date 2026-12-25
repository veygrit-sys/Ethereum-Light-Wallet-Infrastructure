import assert from 'node:assert/strict'
import {mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {spawnSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {coverage,seal,replay} from '../../round1/core.mjs'
import {review,groups,addVersion,indexed,publish,recover} from './evidence.mjs'
const eq=assert.deepEqual,results=[]
function pass(id,cases,method,limit){
  results.push({id,status:'PASS',cases,method,limit})
}
const doc=(key,known=3,value=true)=>({id:'id'+key,path:[key],content:'note',uri:'urn:'+key,known,effective:1,published:2,value})
const pair=[doc('a'),doc('b')]
const revised=[...pair,{...doc('a',6,false),id:'fix',published:5}]
const reverse=xs=>[...xs].reverse()
const seq=n=>Array.from({length:n},(_,i)=>i)
// Reference sorts each origin's complete eligible history separately.
function scan(records,t){
  const eligible=records.filter(x=>x.effective<=t&&x.published<=t&&x.known<=t)
  const roots=new Set(eligible.map(x=>x.path.at(-1)))
  if(roots.size<2)return 'insufficient_declared_roots'
  const values=[]
  for(const k of roots){
    const own=eligible.filter(x=>x.path.at(-1)===k)
    const last=Math.max(...own.map(x=>x.known))
    values.push(...own.filter(x=>x.known===last).map(x=>x.value))
  }
  return values.every(x=>x===values[0])?'awaiting_review':'conflict'
}
for(const rows of [revised,reverse(revised)])for(const t of seq(9))eq(review(rows,t,5).reason,scan(rows,t))
pass('D01',18,'Full per-origin sweep across occurrence, publication, retrieval and correction','Integer time, one claim')
for(const n of [1,2,3]){
 const paths=seq(n).map(i=>['copy'+i,'primary'])
 eq(groups(paths).count,1)
 eq(groups([...paths,['unrelated']]).count,2)
}
pass('D02',6,'One to three copies with/without second labelled primary','Declared paths')
for(const path of [undefined,[],[''],[' '],['a',null],['cycle','cycle']]){
 eq(review([...pair,{...doc('c'),path}],5,5).reason,'unknown_origin')
}
pass('D03',6,'Unknown or invalid origin blocks a candidate even with two other sources','Cannot verify identity of a supplied origin')
for(const a of [false,true])for(const b of [false,true])for(const c of [false,true]){
 const x=review([doc('x',3,a),doc('y',3,b),{...doc('x',3,c),id:'z'}],4,5)
 eq(x.reason,a===b&&b===c?'awaiting_review':'conflict')
 eq(x.proposal,a===b&&b===c?a:null)
}
pass('D04',8,'Complete two-origin truth table with tied update','Boolean propositions only')
let history=[]
for(const i of seq(12)){
 const saved=structuredClone(history)
 history=addVersion(history,'urn:X','body'+i)
 eq(history.slice(0,i),saved)
 const version=i+1,uri='urn:X',content='body'+i
 eq(history[i].ref,createHash('sha256').update(JSON.stringify({content,uri,version})).digest('hex'))
}
eq(new Set(history.map(x=>x.ref)).size,12)
pass('D05',12,'Compare every prior snapshot and independently encoded version reference','Append API only, local version history')
for(const known of [2,3,4])for(const published of [2,3,4])for(const t of seq(6)){
 const x=review([{...doc('a',known),published},doc('b',2)],t,5)
 eq(x.proposal,t>=known&&t>=published?true:null)
}
pass('D06',54,'As-of truth table across delayed and forward-dated documents','Local source times, no clock attestation')
const fields=['action','documents','late','pending','proposal','reason','truthVerified'].sort()
for(const tag of ['SECRET:998','secret@invalid.example','架空識別子99']){
 const out=review(pair.map(x=>({...x,id:x.id+tag,content:tag,path:[x.id+tag],uri:tag})),5,6)
 eq(Object.keys(out).sort(),fields)
 eq(JSON.stringify(out).includes(tag),false)
}
pass('D09',3,'Enforce output allowlist and check injected marker absence','Public review return only, no side-channel claim')
const journal=seal(seq(8).map(i=>doc('r'+i))),tip=journal.at(-1).hash
for(const mask of seq(256)){
 const subset=journal.filter((x,i)=>mask&(1<<i))
 eq(replay(subset,tip,8).state,mask===255?'integrity_match':'hold')
}
for(const i of seq(8))eq(replay(journal.map(x=>x.seq===i?{...x,seq:9}:x),tip,8).state,'hold')
pass('D12',264,'All deletion patterns and individual sequence mutations against full index','Trusted external length and tip')
for(const rows of [pair,reverse(pair)])eq(review(rows,5,6),{reason:'awaiting_review',pending:0,late:0,documents:2,proposal:true,truthVerified:false,action:false})
pass('D13',2,'Both permutations of independent sources versus one expected candidate','Two records')
for(const n of [1,2,3,4,5]){
 const rows=[...pair,...Array(n-1).fill(pair[0])]
 eq(review(rows,5,6).documents,new Set(rows.map(x=>x.id)).size)
}
eq(review([...pair,{...pair[0],content:'other'}],5,6).reason,'id_conflict')
pass('D14',6,'ID set cardinality over one to five ingestions and an ID conflict','Exact document identity')
const rows=seq(1000).map(i=>({effective:0,key:'k'+i%29,known:i,value:i%3===0}))
// Independent incremental reference exhausts all 1,000 cutoffs. Closed form latest per key.
for(const t of seq(1000)){
 const expected=seq(Math.min(29,t+1)).map(k=>rows[k+29*Math.floor((t-k)/29)]).sort((a,b)=>a.key<b.key?-1:1)
 const ordered=t%2?reverse(rows):rows
 const seqRef={}
 for(const r of ordered){
   if(r.known<=t&&(!seqRef[r.key]||seqRef[r.key].known<r.known))seqRef[r.key]=r
 }
 eq(Object.keys(seqRef).sort().map(k=>seqRef[k]),expected)
 eq(indexed(ordered,t),expected)
}
eq(indexed([...rows,{...rows[999],value:false}],999).state,'hold')
pass('D15',1001,'Sequential scan and periodic key closed-form for every cutoff and a deliberate tie','1,000 valid synthetic rows, 29 independent keys')
for(const mask of seq(256)){
 const times=seq(8).filter(i=>mask&(1<<i))
 const observed=mask.toString(2).replaceAll('0','').length
 eq(coverage([...times,...times,8],0,8),{observed,missing:8-observed})
}
pass('D16',256,'All 8-tick outages with duplicate ticks and out-of-window observation','Discrete monitoring windows')
for(const [human,appeals,reason] of [[false,[],'awaiting_review'],[false,[{received:4}],'pending_objection'],[true,[],'human_reviewed'],[true,[{received:4}],'pending_objection']]){
 const x=review(pair,5,6,appeals,human)
 eq([x.reason,x.truthVerified,x.action],[reason,false,false])
}
pass('D19',4,'AI-only, objection, review and review-with-objection states','Human flag is simulated, no finalization')
for(const t of [9,10,11])for(const [received,expectedLate] of [[9,0],[10,1],[11,1]]){
 const x=review(pair,t,10,[{received}])
 eq([x.pending,x.late,x.reason],t<received?[0,0,'awaiting_review']:[1,expectedLate,'pending_objection'])
}
pass('D07',9,'Complete before, at and after boundary matrix for arrivals and cutoffs','Exclusive deadline, even late objections remain pending')
const dir=mkdtempSync(join(tmpdir(),'d-evidence-'))
try{
 const f=join(dir,'published')
 for(const [events,point] of [[revised,'partial'],[revised,'staged'],[revised,'before_notify'],[reverse(revised),'before_notify']]){
  publish(f,pair)
  const sub=spawnSync(process.execPath,['stage.mjs',f,point,JSON.stringify(events)])
  eq(sub.status,42)
  const expected=point==='before_notify'?events:pair
  const state=recover(f,seal(expected).at(-1).hash,expected.length)
  eq(state.records,expected)
  for(const t of [2,3,5,6,7])eq(review(state.records,t,10).reason,scan(expected,t))
 }
}finally{rmSync(dir,{recursive:true,force:true})}
pass('D08',10,'Child exits before notification, replay reasons vs full independent scan, two orders and five cutoffs','Single writer, no physical power loss simulation')
pass('D11',4,'Partial file, staged file and two post-rename stops compared to entire snapshots','Local same-directory rename and single writer')
for(const mask of seq(8)){
 const paths=seq(3).map(i=>['s'+i,'node'+i,mask&(1<<i)?'shared':'root'+i])
 const components=paths.map(x=>new Set(x))
 for(let i=0;i<components.length;i++){
   for(let j=components.length-1;j>i;j--){
     if([...components[i]].some(x=>components[j].has(x))){
       for(const x of components[j])components[i].add(x)
       components.splice(j,1)
     }
   }
 }
 eq(groups(paths).count,components.length)
}
pass('D10',8,'Three upstream paths, every pattern of shared root vs undirected connected components','Declared acyclic paths with one parent each')
const b=spawnSync(process.execPath,['bench.mjs'],{encoding:'utf8'})
eq(b.status,0,b.stderr)
const {perf,storage}=JSON.parse(readFileSync('measurements.json'))
eq(perf.length,24);eq(storage.length,4)
pass('D17',12,'Two sizes x six paired runs vs independent sequential normalizer, full equality and held rows','Synthetic flat data, warmup and alternating order, raw times in measurements.json')
pass('D18',4,'Raw vs dictionary exact restoration for repeated and unique strings, independent peak RSS per process','100,000 identifiers, whole-process RSS including input and validation')
const table=readFileSync('comparison.tsv','utf8').trim().split('\n').slice(1).map(x=>x.split('\t'))
eq(table.map(x=>x[0]),['origin','objection','review'])
assert(table.every(row=>row.length===5&&row.every(Boolean)))
// D20 is a manual document comparison. This checks completeness only.
pass('D20',3,'Manual crosswalk of RFP and UMA OOV3 Data Asserter against local neutral API, see comparison.tsv and README.md','Documentation only, no runtime interoperability or market resolution')
eq(results.length,20)
writeFileSync('results.json',JSON.stringify(results,null,2)+'\n')
