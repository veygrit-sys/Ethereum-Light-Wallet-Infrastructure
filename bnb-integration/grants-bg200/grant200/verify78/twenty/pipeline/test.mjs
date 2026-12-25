import {reviewBytes,reviewFile,fallback} from '../index.mjs'
import {mkdtempSync,readFileSync,writeFileSync,rmSync,readdirSync} from 'node:fs'
import {join} from 'node:path'
import {tmpdir} from 'node:os'
import {spawnSync} from 'node:child_process'
import assert from 'node:assert/strict'
const dir=mkdtempSync(join(tmpdir(),'pipe-control-')),src=join(dir,'req'),dst=join(dir,'out')
const exe=join(process.env.BUDGET_BUILD,'review')
const base={chain:204,asset:'token',agent:'agent',version:'v1'}
const max=(1n<<256n)-1n
const policy={...base,from:0,until:100,revoked:false,limit:String(max),single:String(max),recipients:['r','z']}
const row=(id,units='1',recipient='r',extra={})=>({...base,recipient,id,units:String(units),...extra})
let batches=0,count=0,late=0
function test(rows,mod={},large=false){
 const bytes=Buffer.from(JSON.stringify({p:{...policy,...mod},rows}))
 const expected=fallback(bytes)
 const out=reviewBytes(bytes)
 assert.equal(out.path,'native')
 assert(out.bytes.equals(expected))
 writeFileSync(src,bytes)
 assert.equal(reviewFile(src,dst),'native')
 assert(readFileSync(dst).equals(expected))
 assert(bytes.equals(readFileSync(src)))
 if(large){
  assert(bytes.length>=1048576)
  // Reject after many complete blocks. Neither the target nor a partial
  // staged file may be visible after the driver returns.
  for(const payload of [bytes.subarray(0,-1),Buffer.concat([bytes,Buffer.from('!')])]){
   writeFileSync(src,payload)
   writeFileSync(dst,'preserve')
   const r=spawnSync(exe,[src,dst],{timeout:12000})
   assert.equal(r.status,3)
   assert.equal(readFileSync(dst,'utf8'),'preserve')
   assert.deepEqual(readdirSync(dir).sort(),['out','req'])
   late++
  }
 }
 batches++
 count+=rows.length
}
try{
 const keys=['','a','A','01','001','1','a1','b2','b02','b002','inv-0','inv-00','inv-67108863','inv-67108864',
 '日本語','ß','s\u0000','α\t','x\n','x"','a\\b','e\u0301','é','𠀋'.repeat(128),'𠀋'.repeat(129),
 'x'.repeat(257),'\ud800','\udfff','\u007f','\u0001','\u000b']
 for(const first of ['','inv-1','a0','0','日本語','a','"','\n','x'.repeat(257)]){
  const rows=[row(first,1,'nope'),row(first),row(first,1,'nope',{chain:56})]
  for(const id of keys)rows.push(row(id,0),row(id),row(id,2,'z'),row(id,2,'not_allowed',{chain:56}))
  test(rows)
  test(rows,{limit:'13',single:'2'})
 }
 const scale=(1n<<228n)+451n
 for(const n of [16383,16384,16385,65536,65537]){
  const rows=Array.from({length:n},(_,i)=>{
   const j=i%11===4?i-1:i
   const id=['inv-'+j,'地域'+j,'L'+j+'x','000'+j,'s\\'+j,'00'+j+'\n'][j%6]
   return row(id,scale*BigInt((i*11)%97+1),i%13===5?'other':'r',i%31===3?{chain:56}:{})
  })
  test(rows,{limit:String(scale*BigInt(22*n))},true)
 }
 const held=Array.from({length:18000},(_,i)=>row('tx-'+i,0))
 test(held,{},true)
 // Second spelling of the same string must fall back together.
 const raw=Buffer.from(JSON.stringify({p:policy,rows:[row('AA'),row('ZZ')]}).replace('"ZZ"','"\\u0041A"'))
 assert.equal(reviewBytes(raw).path,'fallback')
 assert.equal(JSON.parse(reviewBytes(raw).bytes).results[1].reason,'replay')
 writeFileSync(src,raw)
 assert.equal(reviewFile(src,dst),'fallback')
 assert(readFileSync(dst).equals(fallback(raw)))
 console.log(JSON.stringify({batches,rows:count,lateRejections:late,alternateSpelling:true,mismatches:0}))
}finally{rmSync(dir,{recursive:true,force:true})}
