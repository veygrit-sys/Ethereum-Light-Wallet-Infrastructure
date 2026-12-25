import {mkdtempSync,rmSync,readFileSync,writeFileSync} from 'node:fs'
import {join} from 'node:path'
import {tmpdir} from 'node:os'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {reviewBytes,reviewFile,fallback} from './index.mjs'
const work=mkdtempSync(join(tmpdir(),'budget20-')),input=join(work,'input'),output=join(work,'output')
const stats={seed:1982734,packets:0,rows:0,fast:0,fallback:0,files:0,rejected:0,fixtureRows:0}
const max=(1n<<256n)-1n
const policy={chain:56,asset:'0x'+'1'.repeat(40),agent:'a',version:'v1',from:0,until:100,revoked:false,limit:String(max),single:String(max),recipients:['m','n','cloud','api']}
function row(id,u,extra={}){
 return {chain:policy.chain,asset:policy.asset,agent:'a',version:'v1',recipient:'m',id:String(id),units:String(u),...extra}
}
function check(p,rows,expectedPath='native',space=0,file=false){
 const bytes=Buffer.from(JSON.stringify({p,rows},null,space))
 const copy=Buffer.from(bytes)
 const expected=fallback(bytes)
 const actual=reviewBytes(bytes)
 assert.equal(actual.path,expectedPath)
 assert(actual.bytes.equals(expected))
 const scratch=Buffer.alloc(expected.length,0xff)
 const again=reviewBytes(bytes,scratch)
 assert.equal(again.path,expectedPath)
 assert(again.bytes.equals(expected))
 assert.equal(reviewBytes(bytes,Buffer.alloc(1)).path,'fallback')
 assert(bytes.equals(copy))
 if(file){
  writeFileSync(input,bytes)
  assert.equal(reviewFile(input,output),expectedPath)
  assert(readFileSync(output).equals(expected))
  assert(readFileSync(input).equals(copy))
  stats.files++
 }
 stats.packets++;stats.rows+=rows.length
 if(expectedPath==='native')stats.fast++
 else stats.fallback++
}
let state=stats.seed
const rnd=n=>{state=(Math.imul(state,1664525)+1013904223)>>>0;return Math.floor(state/4294967296*n)}
const choose=xs=>xs[rnd(xs.length)]
try{
 // Exercise the decimal limb boundaries in both directions, including long cascading borrows.
 for(const pow of [1,15,16,17,18,19,31,32,33,47,48,49,63,64,65,76,77]){
  const u=10n**BigInt(pow)
  for(const offset of [-1n,0n,1n]){
   const v=u+offset
   check({...policy,limit:String(v)},[row('a',1),row('b',v),row('b',v-1n),row('a',3),row('c',max+1n)],'native',0,true)
  }
 }
 for(let j=0;j<360;j++){
  const cap=choose([max,max-11n,0n,9007199254740991n,9007199254740992n,97n,10n**32n,10n**71n])
  const p={...policy,limit:String(cap),single:String(choose([cap,97n,max,1n,0n]))}
  const rows=Array.from({length:1+rnd(215)},(_,i)=>{
   const key=choose(['batch-'+rnd(91),String(i),'r'.repeat(1+rnd(257)),'','',String(11*i+1999)])
   const u=choose([max,max+1n,1n,1n<<192n,0n,1n+BigInt(rnd(1<<24)),cap/7n,'-0','00','1e3','1.0','9'.repeat(rnd(82)),'0x1'])
   return row(key,u,{recipient:choose([...p.recipients,'unknown','']),chain:rnd(12)?56:204})
  })
  check(p,rows,'native',0,j<12)
 }
 for(const id of ['支払','hello"world','a\\b','a\nb','x\u007f','個別の受取先']){
  check(policy,[row(id,123),row(id,456)],'fallback',0,true)
 }
 check(policy,[row('1',1)],'fallback',2,true)
 check(policy,[{...row('a',12),note:'another field'}],'fallback',0,true)
 check(policy,[{id:'k',...row('a',1)}],'fallback',0,true)
 check({...policy,recipients:[]},[row('x',1)],'fallback',0,true)
 // Original target remains intact on invalid requests or coincident paths.
 for(const b of ['{','',JSON.stringify({p:{...policy,revoked:true},rows:[]}),JSON.stringify({p:{...policy,limit:String(max+1n)},rows:[]})]){
  writeFileSync(input,b);writeFileSync(output,'keep')
  assert.throws(()=>reviewFile(input,output));assert.throws(()=>reviewBytes(Buffer.from(b)))
  assert.equal(readFileSync(output,'utf8'),'keep')
  assert.throws(()=>reviewFile(input,input));assert.equal(readFileSync(input,'utf8'),b)
  stats.rejected++
 }
 const wire=Buffer.from(JSON.stringify({p:policy,rows:[]}))
 assert.throws(()=>reviewBytes(wire,wire))
 assert.throws(()=>reviewBytes(Buffer.from(new SharedArrayBuffer(16))))
 assert.throws(()=>reviewBytes(wire,Buffer.from(new SharedArrayBuffer(16))))
 if(process.argv[2]){
  const records=JSON.parse(readFileSync(new URL('manifest.json',import.meta.url)))
  const hash=b=>createHash('sha256').update(b).digest('hex')
  for(const [key,r] of Object.entries(records)){
   const src=join(process.argv[2],key)
   const payload=readFileSync(src)
   assert.equal(hash(payload),r.inputSHA)
   const converted=reviewBytes(payload)
   assert.equal(converted.path,'native')
   assert.equal(hash(converted.bytes),r.responseSHA)
   assert.equal(reviewFile(src,output),'native')
   assert.equal(hash(readFileSync(output)),r.responseSHA)
   stats.fixtureRows+=r.n
  }
 }
 console.log(JSON.stringify({...stats,mismatches:0}))
}finally{rmSync(work,{recursive:true,force:true})}
