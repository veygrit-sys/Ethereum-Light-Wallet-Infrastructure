// Local-only SDK adapter. Sequential requests over a persistent verifier; each batch atomic in SQLite.
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {createInterface} from 'node:readline'
import {fileURLToPath} from 'node:url'
import {makeVerifyRequest} from '../phase2/x402.mjs'
import {openStreamLedger} from './ledger.mjs'
export function openSDK(file,mode='cached'){
 if(!['cached','previous'].includes(mode))throw Error('mode')
 const proc=spawn('python3',[fileURLToPath(new URL('./signature_worker.py',import.meta.url))],{stdio:['pipe','pipe','inherit']})
 const lines=createInterface({input:proc.stdout})[Symbol.asyncIterator](),ledger=openStreamLedger(file)
 let busy=false,closed=false,failed=false
 proc.on('error',()=>{failed=true})
 proc.stdin.on('error',()=>{failed=true})
 async function reserve(input){
  if(busy||closed||failed)throw Error('SDK not ready');busy=true
  try{
   if(!input||!Array.isArray(input.envelopes)||input.envelopes.length<1||input.envelopes.length>1024)throw Error('batch scope')
   const {policy,now,domain}=input,shapes=[],items=[]
   for(const e of input.envelopes){
    const shape=makeVerifyRequest(e.header,e.requirements,policy,now)
    if(!domain||domain.chainId!==shape.row.chain||domain.verifyingContract?.toLowerCase()!==shape.row.asset)throw Error('domain scope')
    shapes.push(shape);items.push({domain,payload:JSON.parse(Buffer.from(e.header,'base64').toString('utf8')).payload,now})
   }
   const frame=JSON.stringify({items,mode})+'\n';if(Buffer.byteLength(frame)>8*1024*1024)throw Error('input limit')
   if(!proc.stdin.write(frame))await once(proc.stdin,'drain')
   const next=await lines.next();if(next.done)throw Error('signature worker closed')
   const r=JSON.parse(next.value).results;if(!Array.isArray(r)||r.length!==shapes.length)throw Error('signature rejected')
   for(let i=0;i<r.length;i++)if(r[i].signer!==shapes[i].row.agent||r[i].signature!=='verified_against_supplied_domain'||r[i].action!==false||!/^0x[0-9a-f]{64}$/.test(r[i].digest))throw Error('signature binding')
   const result=ledger.reserveBatch(policy,shapes.map(s=>s.row),now)
   return {results:result.map((v,i)=>({...v,verification:'signature_verified_supplied_domain_only',digest:r[i].digest,action:false})),settlement:false}
  }finally{busy=false}
 }
 async function close(){if(busy)throw Error('SDK busy');if(closed)return;closed=true;ledger.close();if(proc.exitCode===null){const done=once(proc,'exit');proc.stdin.end();await done}}
 return {reserve,close}
}
