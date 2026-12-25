// Bounded NDJSON adapter, UTF-8 validation and synchronous backpressure.
// Per-chunk commits; earlier successful chunks remain committed if subsequent input is malformed.
import {openSync,closeSync,readSync,writeSync} from 'node:fs'
const decode=new TextDecoder('utf-8',{fatal:true})
export function* rows(path,maxLine=4096){
 const fd=openSync(path,'r'),buf=Buffer.alloc(32768);let tail=Buffer.alloc(0)
 try{
  for(;;){
   const n=readSync(fd,buf,0,buf.length,null);if(!n)break
   const chunk=tail.length?Buffer.concat([tail,buf.subarray(0,n)]):buf.subarray(0,n);let start=0
   for(let i=0;i<chunk.length;i++)if(chunk[i]===10){
    if(i-start>maxLine)throw Error('row limit')
    yield JSON.parse(decode.decode(chunk.subarray(start,i)));start=i+1
   }
   if(chunk.length-start>maxLine)throw Error('row limit');tail=Buffer.from(chunk.subarray(start))
  }
  if(tail.length)yield JSON.parse(decode.decode(tail))
 }finally{closeSync(fd)}
}
export function writeAll(fd,bytes){let i=0;while(i<bytes.length){const n=writeSync(fd,bytes,i,bytes.length-i);if(n<=0)throw Error('write failed');i+=n}}
