// Existing TS/WASM for narrow input, BigInt reference for exact wide input.
// File IO included. No identity/signature/settlement.
import {readFileSync,writeFileSync,openSync,readSync,writeSync,closeSync} from 'node:fs'
import {classify} from '../../../lab/sdk.js'
const [mode,engine,hex,input,output]=process.argv.slice(2)
let left=BigInt('0x'+hex)
if(mode==='narrow'){
 const b=readFileSync(input);if(b.length%4)throw Error('truncated')
 const u=new Uint32Array(b.buffer,b.byteOffset,b.length/4);if(process.arch!=='x64')throw Error('little-endian x64 required')
 writeFileSync(output,classify(u,Number(left),engine))
}else if(mode==='wide'&&engine==='bigint'){
 const fd=openSync(input,'r'),out=openSync(output,'w'),buf=Buffer.alloc(65536),flags=Buffer.alloc(2048)
 try{while(true){let n=0;while(n<buf.length){const k=readSync(fd,buf,n,buf.length-n,null);if(!k)break;n+=k}
 if(!n)break;if(n%32)throw Error('truncated')
 for(let i=0;i<n/32;i++){const at=i*32;let a=0n;for(let j=3;j>=0;j--)a=(a<<64n)|buf.readBigUInt64LE(at+j*8);const ok=a<=left;if(ok)left-=a;flags[i]=Number(ok)}
 const rows=n/32;let done=0;while(done<rows)done+=writeSync(out,flags,done,rows-done)
 }}finally{closeSync(fd);closeSync(out)}
}else throw Error('unsupported')

console.log(readFileSync('/proc/self/status','utf8').match(/^VmHWM:\s+(\d+) kB/m)?.[1]??'')
