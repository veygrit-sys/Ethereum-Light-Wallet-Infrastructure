// Offline differential checks on plain JSON. No clock, RPC, keys or payments.
import assert from 'node:assert/strict'
import {compact,detailed} from './compact.mjs'
import {optimized} from '../performance/optimized.mjs'

const max=(1n<<256n)-1n
const policy={chain:56,asset:'0x'+'1'.repeat(40),agent:'a',version:'v1',
  limit:'100',single:'65',from:10,until:20,revoked:false,recipients:['a','b']}
const row=(id,units='1',patch={})=>({chain:56,asset:policy.asset,agent:'a',version:'v1',id,units,recipient:'a',...patch})
const labels=['ok','replay','scope_or_expiry','policy','budget']
const counts=Object.fromEntries(labels.map(s=>[s,0]))
let batches=0,positions=0,invalidPolicies=0

// Independent reference: scan prior admitted records for exact identity and total.
// Canonical decimal is checked via BigInt round trip, without the product parser.
function oracle(p,rows){
  const ledger=[], codes=[]
  const text=s=>typeof s==='string'&&s.length>=1&&s.length<=256
  for(const r of rows){
    if(ledger.some(x=>x.id===r.id)){codes.push(1);continue}
    if(['chain','agent','asset','version'].some(k=>Object.hasOwn(r,k)===false||r[k]!==p[k])){
      codes.push(2);continue
    }
    let n=-1n
    if(typeof r.units==='string')try{n=BigInt(r.units)}catch{}
    if(n<0n||n>max||n.toString()!==r.units||!text(r.id)||!text(r.recipient)||!p.recipients.includes(r.recipient)){
      codes.push(3);continue
    }
    const sum=ledger.reduce((v,x)=>v+x.units,0n)
    if(!n||n>BigInt(p.single)||sum+n>BigInt(p.limit)){codes.push(4);continue}
    ledger.push({id:r.id,units:n});codes.push(0)
  }
  return {codes,remaining:(BigInt(p.limit)-ledger.reduce((v,x)=>v+x.units,0n)).toString()}
}
function check(rows,patch={},now=10,forced=null){
  const p={...policy,...patch}
  const before=JSON.stringify([p,rows])
  const {codes,remaining}=oracle(p,rows)
  if(forced)assert.deepEqual(codes,forced)
  const old=optimized(p,rows,now)
  const actual=compact(p,rows,now)
  assert.equal(actual.action,false)
  assert.deepEqual(detailed(p,rows,now),old)
  assert.equal(JSON.stringify([p,rows]),before,'inputs mutated')
  assert(actual.verdicts instanceof Uint8Array&&actual.reasons instanceof Uint8Array)
  assert.equal(actual.remaining,remaining)
  assert.equal(actual.verdicts.length,rows.length)
  assert.equal(actual.reasons.length,rows.length)
  assert.equal(old.results.length,rows.length)
  for(const [i,code] of codes.entries()){
    const detail=()=>JSON.stringify({batch:batches,i,expected:labels[code],row:rows[i],policy:p})
    const accepted=Number(code===0)
    if(actual.reasons[i]!==code||actual.verdicts[i]!==accepted)assert.fail(detail())
    const o=old.results[i]
    if(o.action!==false||o.state!==(accepted?'within_declared_budget':'hold')||(!accepted&&o.reason!==labels[code]))assert.fail(detail())
    counts[labels[code]]++
  }
  assert.equal(old.results.findLast(x=>x.state==='within_declared_budget')?.remaining??p.limit,remaining)
  positions+=rows.length;batches++
}
check([])
check([row('0','60'),row('0','61',{chain:204}),row('1','41'),row('1','40'),row('2')],{},10,[0,1,4,0,4])
check([row('a','0'),row('a','00'),row('a','1',{recipient:'c'}),row('a','1',{agent:'z'}),row('a'),row('a')],{},19,[4,3,3,2,0,1])
check([row('p','9'),row('q','8',{version:'v0'}),row('r','1',{asset:'other'}),row('z','1',{recipient:'b'})],{},10,[0,2,2,0])
const ids=['0','00','000','1','01','+1','-0',' 1','1 ','1e1','١','Ａ','__proto__','constructor','|','\0',
  '4294967295','4294967296','9007199254740992','9007199254740993','x'.repeat(256)]
check([...ids,...ids.toReversed()].map(s=>row(s)),{},10,[...ids.map(()=>0),...ids.map(()=>1)])
for(const width of [31,32,33,63,64,65,255,256,257,1024]){
  const dense=Array.from({length:width},(_,i)=>row(String(i)))
  check([...dense,row('00'),dense[0],dense.at(-1)],{limit:'9999'})
  check(dense.toReversed(),{limit:'9999'})
}
const badAmounts=['','-1','0x1','01','0.0','00','1.0','-0','+1','1e3','1\n','2 ',' 7','９','١','\0','9'.repeat(79),String(max+1n),null,false,1,[],{}]
for(const value of badAmounts)check([row('s',value),row('s')],{},10,[3,0])
for(const id of ['',null,false,2,{},[],'x'.repeat(257)])check([row(id)],{},10,[3])
for(const key of ['chain','asset','agent','version','id','units','recipient']){
  const r=row('x');delete r[key];check([r,row('x')])
}
for(const v of [1n,9n,10n,97n,255n,256n,2n**31n,2n**32n,10n**15n,2n**53n-1n,2n**53n,2n**53n+1n,10n**18n,2n**128n,max]){
  const s=String(v)
  check([row('a',s),row('b','1'),row('a',s)],{limit:s,single:s},10,[0,4,1])
  check([row('a',String(v-1n)),row('b'),row('c')],{limit:s,single:s})
  check([row('a',s),row('b')],{limit:String(max),single:String(v-1n)})
}
for(const chain of [56,204])for(const varied of [false,true])for(const take of [0,170,340]){
  const xs=Array.from({length:340},(_,i)=>row(String(i),String(varied?1+i*43%97:1),{chain}))
  const limit=String(xs.slice(0,take).reduce((s,r)=>s+Number(r.units),0))
  check(xs,{chain,limit,single:'97'},19,xs.map((_,i)=>i<take?0:4))
}
let seed=0x8e31b5
function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor((seed/4294967296)*n)}
const pick=xs=>xs[rnd(xs.length)]
for(let j=0;j<200;j++){
  const chain=pick([56,204])
  const limit=pick(['0','70','101','10000000','9007199254740991','9007199254740992',String(max)])
  const single=pick(['1','65','100','9007199254740992',String(max)])
  const requests=Array.from({length:96},(_,i)=>{
    const id=rnd(3)?String(rnd(64)):pick(ids)
    const units=pick([String(rnd(101)),'1',String(max),String(2n**53n+BigInt(rnd(7))),pick(badAmounts),String(1+i%3)])
    const bad=pick([{}, {}, {}, {}, {chain:1},{agent:'other'},{asset:'unknown'},{version:'stale'},{recipient:'c'},{recipient:'b'}])
    return row(id,units,{chain,...bad})
  })
  check(requests,{chain,limit,single},10+rnd(10))
}
for(const [bad,t=10] of [[{revoked:true}],[{chain:1}],[{limit:'01'}],[{single:'-1'}],[{limit:String(max+1n)}],[{agent:'a|b'}],[{version:''}],[{asset:''}],[{recipients:null}],[{},9],[{},20],[{},10.5]]){
  assert.throws(()=>compact({...policy,...bad},[row('x')],t))
  assert.throws(()=>detailed({...policy,...bad},[row("x")],t))
  invalidPolicies++
}
assert(Object.values(counts).every(x=>x>0))
console.log(JSON.stringify({batches,positions,counts,invalidPolicies,seed:'0x8e31b5',mismatches:0}))
for(const cap of ['48000','49000','49001']){
 const p={...policy,recipients:['a'],single:'97',limit:cap}
 for(const id of [i=>String(3*i+10),i=>String(999-i),i=>'order-'+i,i=>i===999?'0':String(i)]){
  const rows=Array.from({length:1000},(_,i)=>row(id(i),String(i%97+1)))
  assert.deepEqual(detailed(p,rows,10),optimized(p,rows,10))
 }
}
