import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {makeVerifyRequest} from '../phase2/x402.mjs'
const verifier=fileURLToPath(new URL('./native_signature.py',import.meta.url))
export function verifyBatch(envelopes,policy,now,domain,mode='native',onMetrics=()=>{}){
 if(!Array.isArray(envelopes)||!envelopes.length||envelopes.length>1024||!['native','reference'].includes(mode))throw Error('batch scope')
 const shapes=[],requests=[]
 for(const e of envelopes){
  const shape=makeVerifyRequest(e.header,e.requirements,policy,now)
  if(!domain||domain.chainId!==shape.row.chain||domain.verifyingContract?.toLowerCase()!==shape.row.asset)throw Error('domain scope')
  shapes.push(shape);requests.push({domain,payload:JSON.parse(Buffer.from(e.header,'base64').toString('utf8')).payload,now})
 }
 const input=JSON.stringify(requests);if(Buffer.byteLength(input)>8*1024*1024)throw Error('input limit')
 const call=spawnSync('python3',[verifier,mode],{input,encoding:'utf8',timeout:120000,maxBuffer:2*1024*1024})
 if(call.status!==0||call.error)throw Error('signature rejected')
 const receipt=JSON.parse(call.stdout),result=receipt.results
 if(!Number.isSafeInteger(receipt.vmhwm_kib)||receipt.vmhwm_kib<=0)throw Error('invalid worker metric')
 onMetrics({worker_vmhwm_kib:receipt.vmhwm_kib})
 if(!Array.isArray(result)||result.length!==shapes.length)throw Error('signature result length')
 return shapes.map((s,i)=>{
  const r=result[i];if(r.signer!==s.row.agent||r.signature!=='verified_against_supplied_domain'||r.action!==false||!/^0x[0-9a-f]{64}$/.test(r.digest))throw Error('signature binding')
  return {row:s.row,digest:r.digest,verification:'signature_verified_supplied_domain_only',action:false}
 })
}
