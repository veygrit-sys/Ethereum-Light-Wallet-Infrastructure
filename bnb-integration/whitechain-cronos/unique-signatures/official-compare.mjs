// SDK v1.0.4 local request construction, exact same inputs, no remote facilitator.
// Ethers is a dependency of the official client, not the remote verification implementation.
import {createRequire} from 'node:module'
import {join,resolve} from 'node:path'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {makeVerifyRequest} from '../phase2/x402.mjs'
const [dir,fixtures]=process.argv.slice(2),require=createRequire(join(resolve(dir),'package.json')),{Facilitator,CronosNetwork}=require('@crypto.com/facilitator-client'),{verifyTypedData,TypedDataEncoder}=require('ethers')
const manifest=require('@crypto.com/facilitator-client/package.json');if(manifest.version!=='1.0.4')throw Error('version')
globalThis.fetch=()=>{throw Error('network disabled')}
const types={TransferWithAuthorization:[{name:'from',type:'address'},{name:'to',type:'address'},{name:'value',type:'uint256'},{name:'validAfter',type:'uint256'},{name:'validBefore',type:'uint256'},{name:'nonce',type:'bytes32'}]}
for(const profile of ['ordinary','wide']){
 const x=JSON.parse(readFileSync(join(fixtures,profile+'.json'),'utf8')),sdk=new Facilitator({network:CronosNetwork.CronosMainnet}),input=x.envelopes
 const expected=input.map(e=>makeVerifyRequest(e.header,e.requirements,x.policy,x.now).request.body)
 const bodies=input.map(e=>sdk.buildVerifyRequest(e.header,e.requirements))
 if(JSON.stringify(expected)!==JSON.stringify(bodies))throw Error('body mismatch')
 const signatureCheck=input.map(e=>{const a=JSON.parse(Buffer.from(e.header,'base64')).payload;const signer=verifyTypedData(x.domain,types,a,a.signature).toLowerCase();if(signer!==a.from.toLowerCase())throw Error('ethers signer mismatch');return TypedDataEncoder.hash(x.domain,types,a)})
 const samples={}
 for(const mode of ['official_builder','equivalent_local_builder','local_policy_plus_builder']){
  samples[mode]=[]
  for(let j=0;j<5;j++){
   const h=createHash('sha256'),t=performance.now()
   for(let i=0;i<50000;i++){const e=input[i%input.length];const v=mode==='official_builder'?sdk.buildVerifyRequest(e.header,e.requirements):mode==='equivalent_local_builder'?{x402Version:1,paymentHeader:e.header,paymentRequirements:e.requirements}:makeVerifyRequest(e.header,e.requirements,x.policy,x.now).request.body;h.update(JSON.stringify(v))}
   samples[mode].push({ms:performance.now()-t,sha256:h.digest('hex')})
  }
 }
 if(new Set(Object.values(samples).flat().map(z=>z.sha256)).size!==1)throw Error('output mismatch')
 console.log(JSON.stringify({profile,official_version:manifest.version,rows:50000,distinct:input.length,signature_dependency_matches:signatureCheck.length,digest_sha256:createHash('sha256').update(JSON.stringify(signatureCheck)).digest('hex'),samples,scope:'same body construction+JSON serialization+hash; policy-plus-builder adds validation; ethers dependency local verification, remote facilitator not called'}))
}
