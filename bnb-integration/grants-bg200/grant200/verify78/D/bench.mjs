import {normalize,encode,decode} from './evidence.mjs'
import {spawnSync} from 'node:child_process'
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
const [, , set,format]=process.argv
if(set){
 const rows=Array.from({length:100000},(_,i)=>'urn:record:'+(set==='repeat'?i%10:i))
 const payload=JSON.stringify(format==='raw'?rows:encode(rows))
 const copy=JSON.parse(payload)
 const out=format==='raw'?copy:decode(copy)
 assert.deepEqual(out,rows)
 console.log(JSON.stringify({set,format,n:rows.length,bytes:Buffer.byteLength(payload),maxRSSKiB:process.resourceUsage().maxRSS,restored:true}))
}else{
 const perf=[],storage=[]
 function reference(rows){
   const valid=[],held=[]
   rows.forEach(({key,effective,known,value},i)=>{
     if(typeof key!=='string'||!(/\S/u.test(key))||!(value===true||value===false)||
       ![known,effective].every(n=>Number.isSafeInteger(n)&&n>=0)||effective>known)held.push(i)
     else valid.push({effective,key:key.replace(/^\s+|\s+$/gu,''),value,known})
   })
   return {valid,held}
 }
 for(const n of [10000,100000]){
   const rows=Array.from({length:n},(_,i)=>({key:i%25?' key'+i+' ':' ',value:i%2===0,known:i,effective:0}))
   for(const fn of [normalize,reference])fn(rows.slice(0,1000))
   const expected=reference(rows)
   for(let run=0;run<6;run++){
     for(const fn of run%2?[reference,normalize]:[normalize,reference]){
       const t=performance.now(),out=fn(rows),ms=performance.now()-t
       assert.deepEqual(out,expected)
       assert.equal(out.held.length,n/25)
       perf.push({n,run,fn:fn.name,ms,held:out.held.length,holdFraction:out.held.length/n})
     }
   }
 }
 for(const type of ['repeat','distinct'])for(const format of ['raw','dictionary']){
   const sub=spawnSync(process.execPath,['bench.mjs',type,format],{encoding:'utf8'})
   assert.equal(sub.status,0,sub.stderr)
   storage.push(JSON.parse(sub.stdout))
 }
 writeFileSync('measurements.json',JSON.stringify({node:process.version,platform:process.platform,arch:process.arch,perf,storage},null,2)+'\n')
}
