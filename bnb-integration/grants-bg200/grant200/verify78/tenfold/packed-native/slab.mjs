import {frame,packed} from '../sdk.mjs'
import {prepare,allocate} from '../reuse/slab.mjs'
import {createRequire} from 'node:module'
import {resolve} from 'node:path'
export {prepare,allocate}
if(!process.env.TENFOLD_BUILD)throw Error('use packed-native/build.sh')
const {scan}=createRequire(import.meta.url)(resolve(process.env.TENFOLD_BUILD,'packed.node'))
const view=x=>Buffer.from(x.buffer,x.byteOffset,x.byteLength)
export function packedInto(p,bytes,t,out){
 const input=frame(p,bytes,t,true)
 const {n,ids,units}=input
 const limit=Number(p.limit),single=Number(p.single)
 if(!Number.isSafeInteger(limit)||!Number.isSafeInteger(single))throw RangeError('large balances require decodeReview')
 const {balances}=prepare(input,out)
 // Same header, code initialization and input copy as in the SDK adapter.
 if(n&&scan(view(ids),view(units),limit,single,view(balances))!==n)
  out.set(packed(p,bytes,t))
 return out
}
