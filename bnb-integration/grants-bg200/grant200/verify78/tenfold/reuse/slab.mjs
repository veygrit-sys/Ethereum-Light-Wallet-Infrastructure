// BPE1 input and BPR1 output. Caller owns a plain, exclusive fixed-size output.
// All views of that output expire on reuse. Local review, no network or payment.
import {frame,packed} from '../sdk.mjs'

export function allocate(n,inputLength){
 if(!Number.isSafeInteger(n)||n<0||!Number.isSafeInteger(inputLength)||inputLength<0)throw RangeError('size')
 return new Uint8Array(8+9*n+inputLength)
}
// Shared by both measured paths. Every byte except balances is overwritten here.
export function prepare({b,n},out){
 if(!(out instanceof Uint8Array)||Object.getPrototypeOf(out)!==Uint8Array.prototype||
    !(out.buffer instanceof ArrayBuffer)||out.buffer.resizable||out.buffer===b.buffer||
    out.byteOffset!==0||out.byteLength!==out.buffer.byteLength||out.length!==8+9*n+b.length)
  throw TypeError('expected separate exclusive fixed-size Uint8Array')
 const header=new Uint32Array(out.buffer,0,2)
 header[0]=0x31525042
 header[1]=n
 out.fill(0,8+8*n,8+9*n)
 out.set(b,8+9*n)
 return {out,balances:new Float64Array(out.buffer,8,n)}
}
export function packedInto(p,bytes,t,out){
 const input=frame(p,bytes,t,true)
 const {n,ids,units}=input
 const left0=Number(p.limit),single=Number(p.single)
 if(!Number.isSafeInteger(left0)||!Number.isSafeInteger(single))throw RangeError('large balances require decodeReview')
 const {balances}=prepare(input,out)
 // Exact dense prefix only. For any failure replace even the speculative prefix.
 // Unsigned predecessor in [0, bound) implies u in [1, bound] for u32.
 const bound=Math.min(single,0xffffffff)
 let left=left0
 for(let i=0;i<n;i++){
  const u=units[i]
  if(ids[i]!==i || ((u-1)>>>0)>=bound || u>left){
   out.set(packed(p,bytes,t))
   return out
  }
  left-=u
  balances[i]=left
 }
 return out
}
