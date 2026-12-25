import {reconcile as r} from './reconcile.mjs'
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
import {gzipSync} from 'node:zlib'
const addr=i=>'0x'+i.toString(16).padStart(40,'0')
let n=0
for(const chain of [56,204])for(const units of ['1','100','9007199254740993',String(2n**256n-1n)]){
 const b={chain,token:addr(14),to:addr(15),id:'a',units}
 const e={...b,id:'wrong',log:0,tx:'0x'+'a'.repeat(64),status:'observed'}
 for(const linear of [false,true]){
 function test(bs,es,expect){assert.deepEqual(r(bs,es,linear).map(x=>x.state),expect);n++}
 assert.deepEqual(r([b],[e],linear),[{state:'candidate',invoice:'a'}]);n++
 test([b],[e,e],['candidate','duplicate'])
 test([b],[e,{...e,status:'removed'}],['removed','removed'])
 test([b],[{...e,status:'removed'},e],['removed','removed'])
 test([b],[e,{...e,log:1}],['multiple','multiple'])
 test([b],[e,{...e,to:addr(2)}],['conflict','conflict'])
 test([b],[{...e,status:'pending'}],['pending'])
 test([b,{...b,id:'b'}],[e],['ambiguous'])
 test([b],[{...e,chain:260-chain}],['unmatched'])
 test([b],[{...e,token:addr(2)}],['unmatched'])
 for(const units of ['0','01','-1','1.0',String(2n**256n)]){assert.throws(()=>r([b],[{...e,units}],linear));n++}
 assert.throws(()=>r([b,b],[e],linear));n++
 }
}
const bills=Array.from({length:1000},(_,i)=>({id:String(i),chain:i%2?56:204,to:addr(i+1),token:addr(9999),units:'100'}))
const events=bills.map(({id,...b},i)=>({...b,log:0,tx:'0x'+i.toString(16).padStart(64,'0'),units:['99','100','101'][i%3],status:'observed'}))
const expected=bills.map((b,i)=>i%3===1?{state:'candidate',invoice:b.id}:{state:i%3?'over':'under'})
const raw=JSON.stringify(events)
console.log({assertions:n,node:process.version,bytes:Buffer.byteLength(raw),gzip:gzipSync(raw).length})
for(const linear of [true,false,false,true,true,false]){
 const cpu=process.cpuUsage(),t=performance.now(),out=r(bills,events,linear),ms=performance.now()-t,used=process.cpuUsage(cpu)
 assert.deepEqual(out,expected)
 console.log({linear,ms,cpu_us:used.user+used.system,rss:process.memoryUsage().rss})
}
