// Original preflight contract adapted to fixed-width native arithmetic. JSON remains canonical caller input.
import {mkdtempSync,writeFileSync,readFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {spawnSync} from 'node:child_process'
const MAX=(1n<<256n)-1n,LIM32=0xffffffffn
const address=x=>typeof x==='string'&&x===x.trim()&&/^0x[0-9a-f]{40}$/.test(x)
const label=x=>typeof x==='string'&&x===x.trim()&&/^[A-Za-z0-9_.:-]{1,128}$/.test(x)
function units(x){if(typeof x!=='string'||x!==x.trim()||! /^(0|[1-9][0-9]{0,77})$/.test(x))throw Error('invalid units');const n=BigInt(x);if(n>MAX)throw Error('uint256 overflow');return n}
const statuses=['invalid_id','duplicate_id','scope_mismatch','invalid_units','single_limit','within_declared_budget','batch_limit']
export function preflightNative(policy,rows,now,binary){
 if(!policy||![25,338].includes(policy.chain)||!address(policy.asset)||!address(policy.agent)||!label(policy.revision)||policy.revoked!==false||!Number.isSafeInteger(now)||!Number.isSafeInteger(policy.from)||!Number.isSafeInteger(policy.until)||policy.from<0||now<policy.from||now>=policy.until||!Array.isArray(policy.recipients)||policy.recipients.length<1||policy.recipients.length>1024||!policy.recipients.every(address)||!Array.isArray(rows)||rows.length>1000000)throw Error('invalid policy or scope')
 const total=units(policy.limit),single=units(policy.single),recipients=new Set(policy.recipients),counts=new Map()
 for(const r of rows)if(r&&label(r.id))counts.set(r.id,(counts.get(r.id)??0)+1)
 let narrow=total<=LIM32&&single<=LIM32
 const width=narrow?4:32,packed=Buffer.allocUnsafe(rows.length*width),state=new Uint8Array(rows.length),idx=new Uint32Array(rows.length);let n=0
 for(let i=0;i<rows.length;i++){
  const r=rows[i]
  if(!r||!label(r.id)){state[i]=0;continue}
  if(counts.get(r.id)!==1){state[i]=1;continue}
  if(r.chain!==policy.chain||r.asset!==policy.asset||r.agent!==policy.agent||r.revision!==policy.revision||!recipients.has(r.recipient)){state[i]=2;continue}
  let a;try{a=units(r.units)}catch{state[i]=3;continue}
  if(a===0n||a>single){state[i]=4;continue}
  idx[n]=i
  if(narrow)packed.writeUInt32LE(Number(a),n*width)
  else for(let j=0;j<4;j++)packed.writeBigUInt64LE((a>>BigInt(j*64))&((1n<<64n)-1n),n*width+8*j)
  n++
 }
 let remaining=total
 if(n){
  const d=mkdtempSync(join(tmpdir(),'fixed-budget-'))
  try{
   const f=join(d,'in'),o=join(d,'out');writeFileSync(f,packed.subarray(0,n*width))
   const run=spawnSync(binary,[narrow?'narrow':'wide',total.toString(16),f,o],{encoding:'utf8',timeout:30000,maxBuffer:65536})
   if(run.status!==0||run.error)throw Error('native kernel failed')
   const flags=readFileSync(o);if(flags.length!==n)throw Error('native result length')
   for(let i=0;i<n;i++){
    let a=0n;if(narrow)a=BigInt(packed.readUInt32LE(i*width));else for(let j=3;j>=0;j--)a=(a<<64n)|packed.readBigUInt64LE(i*width+j*8)
    // Independent sequential check: never trust the native process to grant overspend.
    const ok=a<=remaining;if(flags[i]!==Number(ok))throw Error('native output mismatch')
    if(ok)remaining-=a;state[idx[i]]=ok?5:6
   }
  }finally{rmSync(d,{recursive:true,force:true})}
 }
 return {results:Array.from(state,x=>({status:statuses[x],action:false})),remaining:String(remaining),kernel:'native_checked'}
}
