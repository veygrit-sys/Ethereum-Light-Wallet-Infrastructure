// Application-specific witness and constraint encoding for the published r1cs/wtns formats.
// All proving, key generation and verification use upstream snarkjs. In-memory fixtures only.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const dist=fs.readFileSync(process.env.SNARKJS_BUNDLE)
const blob=crypto.createHash('sha1').update('blob '+dist.length+'\0').update(dist).digest('hex')
assert.equal(blob,'f49f55c331d237e737f2b2dabba465087dfd4350')
const sn=vm.runInThisContext(dist.toString('utf8')+'\nsnarkjs')
const mem=()=>({type:'mem'})
const join=(...xs)=>Buffer.concat(xs)
const u32=x=>{const b=Buffer.alloc(4);b.writeUInt32LE(x);return b}
const u64=x=>{const b=Buffer.alloc(8);b.writeBigUInt64LE(BigInt(x));return b}
const le=x=>Buffer.from(x.toString(16).padStart(64,'0'),'hex').reverse()
function binary(tag,version,...parts){
 return new Uint8Array(join(Buffer.from(tag),u32(version),u32(parts.length),
  ...parts.map((data,i)=>join(u32(i+1),u64(data.length),data))))
}
function encode(xs,r,corrupt=false){
 const n=xs.length, vals=[1,...xs.map(x=>Math.floor((3*x+2)/4))]
 if(corrupt)vals[1]+=1
 const constraints=[],lc=(...terms)=>join(u32(terms.length),...terms.map(([idx,v])=>join(u32(idx),le((r+BigInt(v))%r))))
 for(let j=0;j<n;j++){
  const x=xs[j], rem=(3*x+2)%4
  assert(Number.isSafeInteger(x)&&x>=0&&x<=255)
  // Ten Boolean private wires per item. Eight represent x, two the remainder.
  const lhs=[[0,2]],rhs=[[1+j,4]]
  for(let k=0;k<10;k++){
   const i=vals.length
   vals.push(k<8?(x>>k)&1:(rem>>(k-8))&1)
   constraints.push(join(lc([i,1]),lc([0,-1],[i,1]),lc()))
   if(k<8)lhs.push([i,3*(2**k)])
   else rhs.push([i,2**(k-8)])
  }
  constraints.push(join(lc(...lhs),lc([0,1]),lc(...rhs)))
 }
 const hdr=join(u32(32),le(r),u32(vals.length))
 const r1cs=binary('r1cs',1,join(hdr,u32(n),u32(0),u32(n*10),u64(vals.length),u32(constraints.length)),
    join(...constraints),join(...vals.map((v,i)=>u64(i))))
 const wtns=binary('wtns',2,hdr,join(...vals.map(v=>le(BigInt(v)))))
 return {r1cs,wtns}
}
async function verifyOutputs(vk,signals,proof,n){
 if(!Array.isArray(signals)||signals.length!==n||!signals.every(x=>
  typeof x==='string'&&/^(0|[1-9][0-9]{0,2})$/.test(x)&&Number(x)<=191))return false
 return sn.groth16.verify(vk,signals,proof)
}
async function main(){
 const {model}=await import('../../../round1/core.mjs')
 const curve=await sn.curves.getCurveFromName('bn128')
 const [a,b,c]=[mem(),mem(),mem()]
 await sn.powersOfTau.newAccumulator(curve,7,a)
 await sn.powersOfTau.contribute(a,b,'offline-test-only',crypto.randomUUID())
 await sn.powersOfTau.preparePhase2(b,c)
 const rows=[]
 for(const n of [1,2,4]){
  const xs=[127,0,254,255].slice(0,n),outputs=xs.map(x=>String(model(x)))
  const {r1cs,wtns}=encode(xs,curve.r)
  assert.equal(await sn.wtns.check(r1cs,wtns),true)
  assert.equal(await sn.wtns.check(r1cs,encode(xs,curve.r,true).wtns,{info(){},warn(){},debug(){},error(){}}),false)
  const k0=mem(),k=mem()
  const start=performance.now()
  await sn.zKey.newZKey(r1cs,c.data,k0)
  await sn.zKey.contribute(k0,k,'single-user-test',crypto.randomUUID())
  const vk=await sn.zKey.exportVerificationKey(k.data)
  const setupMs=performance.now()-start
  const t0=performance.now()
  const {proof,publicSignals}=await sn.groth16.prove(k.data,wtns)
  const t1=performance.now()
  const valid=await verifyOutputs(vk,publicSignals,proof,n)
  const t2=performance.now()
  assert.deepEqual(publicSignals,outputs);assert.equal(valid,true)
  const bad=outputs.slice();bad[0]=String(+bad[0]+1)
  assert.equal(await verifyOutputs(vk,bad,proof,n),false)
  for(const first of ['192','-1','095',95])assert.equal(
   await verifyOutputs(vk,[first,...outputs.slice(1)],proof,n),false)
  const row={n,outputs,setupMs,proveMs:t1-t0,verifyMs:t2-t1,proofJsonBytes:Buffer.byteLength(JSON.stringify(proof)),
    malformedOutputRejections:4,invalidWitnessRejected:true,invalidPublicOutputRejected:true,valid}
  rows.push(row);console.log(row)
 }
 fs.writeFileSync('measured.json',JSON.stringify({blob,node:process.version,rows},null,2)+'\n')
}
main().then(()=>process.exit(0)).catch(e=>{console.error(e);process.exit(1)})
