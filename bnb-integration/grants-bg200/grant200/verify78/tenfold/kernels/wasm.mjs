import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const [path,kind,mode]=process.argv.slice(2)
const {instance}=await WebAssembly.instantiate(readFileSync(path+'/kernel.wasm'))
const {review,memory,__heap_base}=instance.exports
const n=100000, base=(Number(__heap_base.value)+7)&~7
const ptr=[base,base+4*n,base+8*n,base+16*n]
memory.grow(Math.ceil((base+17*n-memory.buffer.byteLength)/65536))
const ids=new Uint32Array(memory.buffer,ptr[0],n)
const amounts=new Uint32Array(memory.buffer,ptr[1],n)
const left=new BigUint64Array(memory.buffer,ptr[2],n)
const ok=new Uint8Array(memory.buffer,ptr[3],n)
if(kind==='check'){
 const counts=[0,0]
 for(const [idx,a,cap,single,fixed,expect] of JSON.parse(readFileSync(path+'/cases.json'))){
  assert(idx.length<=n)
  ids.set(idx);amounts.set(a);left.fill(9n,0,a.length);ok.fill(2,0,a.length)
  const status=review(ptr[0],ptr[1],a.length,BigInt(cap),single,fixed,ptr[2],ptr[3])
  assert.equal(status,Number(expect!==null))
  counts[status]++
  for(let i=0;i<a.length;i++){
   assert.equal(left[i].toString(),expect?expect[i][0]:'9')
   assert.equal(ok[i],expect?expect[i][1]:2)
  }
 }
 console.log(JSON.stringify(counts))
}else{
 const copy=mode==='copy',fixed=Number(kind==='fixed')
 const sourceID=copy?new Uint32Array(n):ids,sourceAmt=copy?new Uint32Array(n):amounts
 const dstLeft=copy?new BigUint64Array(n):left,dstOK=copy?new Uint8Array(n):ok
 let cap=0n
 for(let i=0;i<n;i++){sourceID[i]=i;sourceAmt[i]=fixed?1:1+i*43%97;cap+=BigInt(sourceAmt[i])}
 const times=[]
 for(let j=0;j<36;j++){
  const t=process.hrtime.bigint()
  if(copy){ids.set(sourceID);amounts.set(sourceAmt)}
  const rc=review(ptr[0],ptr[1],n,cap,97,fixed,ptr[2],ptr[3])
  if(copy){dstLeft.set(left);dstOK.set(ok)}
  const elapsed=Number(process.hrtime.bigint()-t)
  assert.equal(rc,1);assert.equal(dstLeft[n-1],0n);assert.equal(dstOK[n-1],1)
  if(j>=5)times.push(elapsed)
 }
 for(let i=0;i<n;i++){cap-=BigInt(sourceAmt[i]);assert.equal(dstLeft[i],cap);assert.equal(dstOK[i],1)}
 console.log(JSON.stringify([times,process.resourceUsage().maxRSS]))
}
