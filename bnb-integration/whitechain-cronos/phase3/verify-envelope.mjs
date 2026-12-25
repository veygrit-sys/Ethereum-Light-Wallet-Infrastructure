// Local cryptographic verification bridge. No settlement, no on-chain state, no automatic reservation.
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {makeVerifyRequest} from '../phase2/x402.mjs'
const verifier=fileURLToPath(new URL('./eip3009.py',import.meta.url))
export function verifyLocalEnvelope(header,requirements,policy,now,trustedDomain){
 const shape=makeVerifyRequest(header,requirements,policy,now)
 if(!trustedDomain||trustedDomain.chainId!==shape.row.chain||trustedDomain.verifyingContract?.toLowerCase()!==shape.row.asset)throw Error('domain scope')
 const payload=JSON.parse(Buffer.from(header,'base64').toString('utf8')).payload
 const call=spawnSync('python3',[verifier],{input:JSON.stringify({domain:trustedDomain,payload,now}),encoding:'utf8',timeout:10000,maxBuffer:65536})
 if(call.status!==0||call.error)throw Error('signature rejected')
 const checked=JSON.parse(call.stdout)
 if(checked.signer!==shape.row.agent||checked.signature!=='verified_against_supplied_domain'||checked.action!==false)throw Error('signature mismatch')
 return {...shape,verification:'signature_verified_supplied_domain_only',digest:checked.digest,action:false}
}
