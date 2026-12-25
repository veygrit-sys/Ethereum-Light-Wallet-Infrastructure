// Internal fast path for immutable ordinary Node Buffers. The general path owns
// all other JSON forms and preserves the normal parser and reviewer errors.
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
import {detailed} from '../sdk.mjs'
if(!process.env.TENFOLD_BUILD)throw Error('set TENFOLD_BUILD and run native/build.sh')
const {scan,write}=createRequire(import.meta.url)(resolve(process.env.TENFOLD_BUILD,'tenfold.node'))
const start=Buffer.from('{"p":'),marker=Buffer.from(',"rows":[')
function fallback(input){
 const {p,rows}=JSON.parse(input)
 return Buffer.from(JSON.stringify(detailed(p,rows,0)))
}
function processJson(input,Tracker){
 if(!Buffer.isBuffer(input))throw TypeError('Buffer required')
 if(!(input.buffer instanceof ArrayBuffer)||input.buffer.resizable||input.length>256*1024*1024||
    !input.subarray(0,start.length).equals(start)||input.at(-2)!==93||input.at(-1)!==125)
   return fallback(input)
 const end=input.subarray(0,65536).indexOf(marker,start.length)
 if(end<0)return fallback(input)
 const bytes=input.subarray(start.length,end)
 let p
 try{p=JSON.parse(bytes)}catch{return fallback(input)}
 if(!bytes.equals(Buffer.from(JSON.stringify(p))))return fallback(input)
 detailed(p,[],0)
 const cap=Number(p.limit),single=Number(p.single)
 if(p.recipients.length!==1||!Number.isSafeInteger(cap)||!Number.isSafeInteger(single))return fallback(input)
 const base={chain:p.chain,asset:p.asset,agent:p.agent,version:p.version,recipient:p.recipients[0]}
 const prefix=Buffer.from(JSON.stringify(base).slice(0,-1)+',"id":"')
 const rows=input.subarray(end+marker.length,-2)
 // Every row contains at least the prefix, one digit in each column, and delimiters.
 const history=Buffer.alloc(8*Math.floor(rows.length/(prefix.length+2)))
 const count=scan(rows,prefix,cap,single,history)
 if(!Number.isInteger(count)||count<1)return fallback(input)
 const used=history.subarray(0,count*8)
 if(Tracker){
  // Control measures the added work of the upstream tracker on the exact
  // amounts admitted by the native path. No tracker is shared between calls.
  const tracker=new Tracker({[p.asset]:BigInt(p.limit)})
  const left=new Float64Array(used.buffer,used.byteOffset,count)
  let prev=cap
  for(let i=0;i<count;i++){
   tracker.reserve(p.asset,BigInt(prev-left[i]))
   prev=left[i]
  }
  if(tracker.spent(p.asset)!==BigInt(cap-prev))throw Error('inconsistent tracker')
 }
 return write(rows,used)??fallback(input)
}
export function fastJson(input){return processJson(input,null)}
export function controlJson(input,Tracker){
 if(typeof Tracker!=='function')throw TypeError('tracker required')
 return processJson(input,Tracker)
}
