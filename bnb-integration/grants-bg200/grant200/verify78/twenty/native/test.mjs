import {detailed} from '../../tenfold/sdk.mjs'
import {spawnSync} from 'node:child_process'
import {writeFileSync,readFileSync,mkdtempSync,rmSync,existsSync,unlinkSync,readdirSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import assert from 'node:assert/strict'
const cli=resolve(process.argv[2])
const dir=mkdtempSync(join(tmpdir(),'review-test-'))
const source=join(dir,'input')
const target=join(dir,'output')
const p={chain:56,asset:'0x'+'1'.repeat(40),agent:'a',version:'v1',from:0,until:100,revoked:false,limit:'100',single:'97',recipients:['m']}
const row=(id,u,q={})=>({chain:56,asset:p.asset,agent:'a',version:'v1',recipient:'m',id:String(id),units:String(u),...q})
const max=(1n<<256n)-1n
const stats={batches:0,rows:0,unsupported:0,accepted:0,replay:0,scope_or_expiry:0,budget:0,policy:0}
function run(payload){
 writeFileSync(source,payload)
 const result=spawnSync(cli,[source,target],{encoding:'utf8'})
 if(result.error)throw result.error
 assert.equal(result.signal,null)
 return result
}
function test(rows,policy=p){
 const expected=detailed(policy,rows,0)
 const payload=JSON.stringify({p:policy,rows})
 const {status,stdout}=run(payload)
 assert.equal(status,0,payload.slice(0,800))
 assert.match(stdout,/^[0-9]+[.][0-9]+,[0-9]+\n$/)
 assert(readFileSync(target).equals(Buffer.from(JSON.stringify(expected))),payload.slice(0,800))
 assert.equal(readFileSync(source,'utf8'),payload)
 assert.deepEqual(readdirSync(dir).sort(),['input','output'])
 stats.batches++
 stats.rows+=rows.length
 for(const x of expected.results)stats[x.reason??'accepted']++
}
function unsupported(payload){
 const seed='existing'
 if(stats.unsupported%2===0)writeFileSync(target,seed)
 else if(existsSync(target))unlinkSync(target)
 const {status,stdout}=run(payload)
 assert.equal(status,3,payload.slice(0,800))
 assert.equal(stdout,'')
 if(stats.unsupported%2===0)assert.equal(readFileSync(target,'utf8'),seed)
 else assert(!existsSync(target))
 assert(!readdirSync(dir).some(s=>s.includes('.stage.')))
 stats.unsupported++
}

try{
 test([])
 test([row(0,1),row(1,99),row(1,96),row(1,1),row(2,4),row(2,3)])
 test([row('not-consecutive',60),row('x',41),row('y',40),row('x',1),row('y',0,{chain:204})])
 test([row('A',10),row('B',5),row('A',3,{agent:'q'}),row('a',9,{recipient:'x'}),row('a',1,{recipient:'n'})],{...p,recipients:['n','m','n']})
 test([row('1',0),row('1',3),row('01',3),row('1 ',4),row('1',1),row('~',2),row(' ',1),row('',1),row('x'.repeat(256),1),row('x'.repeat(257),1)])
 test([row('0',1),row('3',1),row('6',1),row('9',97)],{...p,until:Number.MAX_SAFE_INTEGER})
 for(const units of ['00','01','-1','1.0','1e0','','+7',' 0','0','1','97','98','9'.repeat(78),'9'.repeat(79),max,max+1n]){
  test([row('x',units),row('x',1)])
 }
 for(const [cap,single] of [[max,max],[max,97n],[97n,max],[10n**77n,10n**76n],[10n**18n-1n,10n**18n-1n],[10n**18n,10n**18n]]){
  test([row('k',max+1n),row('k',1),row('m',max),row('n',cap-1n),row('k',2),row('n',5)],{...p,limit:String(cap),single:String(single)})
 }
 let seed=13897
 const pick=a=>a[(seed=(Math.imul(seed,1664525)+1013904223)>>>0)%a.length]
 for(let k=0;k<16;k++){
  const cap=pick([max,max-5n,1234567890123456789n,0n,10n**65n,100n,10n**40n])
  const single=pick([max,7n,0n,40n,1000000000n,max-1n])
  const policy={...p,chain:k%2?56:204,limit:String(cap),single:String(single),recipients:['x','m','n','q']}
  const rows=Array.from({length:257},(_,i)=>row(pick(['2','003',String(i),'R'+i,'X'+(257-i),'a_1']),pick([1,3,12,0,'',max,max-1n,cap/3n,cap/7n,max+1n,10n**50n]),{chain:pick([56,204,policy.chain]),recipient:pick(['m','x','n','r']),asset:pick([p.asset,p.asset,'bad'])}))
  test(rows,policy)
 }
 for(const varied of [true,false]){
  const rows=Array.from({length:5300},(_,i)=>row(i*3,varied?1+(i*43)%97:1))
  test(rows,{...p,limit:String(rows.reduce((s,r)=>s+Number(r.units),0))})
  test(rows.map((r,i)=>i%2?r:{...r,recipient:'bad'}),{...p,limit:String(max)})
 }
 test(Array.from({length:2300},(_,i)=>row('order'+(2300-i),(10n**70n+BigInt(i)))),{...p,limit:String(max),single:String(max)})
 const input=JSON.stringify({p,rows:[row('x',1),row('y',2)]})
 for(const patch of [{chain:1},{revoked:true},{limit:'01'},{limit:String(max+1n)},{single:'-2'},{agent:'|'},{asset:''},{recipients:[]},{recipients:['']},{from:1},{until:0},{until:2**53}]){
  unsupported(JSON.stringify({p:{...p,...patch},rows:[row(0,1)]}))
 }
 for(const id of ['日本語','\\','"','x\ny','\t'])unsupported(JSON.stringify({p,rows:[row(id,1)]}))
 for(const invalid of ['',input+' ',input+',',input.slice(0,-1),input.slice(0,-2),input.replace('},{','},,{'),input.replace('}]}','},]}'),input.replace('[{"chain"','[ {"chain"'),input.replace('"id":"x"','"id":42'),input.replace('"units":"1"','"units":"1","units":"1"')])unsupported(invalid)
 writeFileSync(source,input)
 const same=spawnSync(cli,[source,source])
 assert.equal(same.status,2)
 assert.equal(readFileSync(source,'utf8'),input)
 console.log(JSON.stringify(stats))
}finally{rmSync(dir,{recursive:true,force:true})}
