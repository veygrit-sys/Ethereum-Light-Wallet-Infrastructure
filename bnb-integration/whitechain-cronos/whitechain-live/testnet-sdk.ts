// Public read-only SDK check; no account keys or transaction methods.
import {createReader,curlTransport} from '../../sdk.ts'
import {execFile} from 'node:child_process'
import {readFileSync} from 'node:fs'
const net='whitechain-sepolia'
const direct=process.argv.includes('--live')
const fixture=process.argv[2]
const rec=direct?null:JSON.parse(readFileSync(fixture,'utf8'))
// Public fixed endpoint with bounded requests. createReader validates each call and response.
// No transport redirect, no write methods, no arbitrary RPC URL.
const transport=direct?async (body:string)=>new Promise<string>((resolve,reject)=>{
 const child=execFile('curl',['-q','-sS','--fail','--proto','=https','--max-time','20','--max-filesize','2097152','-H','content-type: application/json','--data-binary','@-','https://rpc.testnet.whitechain.io'],{timeout:22000,maxBuffer:2097152},(e,stdout)=>e?reject(e):resolve(String(stdout)));child.stdin?.end(body)
}):async (body:string)=>{
 const req=JSON.parse(body);const x=rec.l2.find((v:any)=>v.method===req.method&&JSON.stringify(v.params)===JSON.stringify(req.params));
 if(!x)throw Error('offline receipt lacks request')
 return JSON.stringify({jsonrpc:'2.0',id:req.id,result:x.result})
}
const reader=createReader(net,transport)
const h=await reader.read('eth_getBlockByNumber',['finalized',false]) as Record<string,unknown>
const result={network:net,chainId:1874,height:h.number,blockHash:h.hash,stateRoot:h.stateRoot,source:direct?'public RPC':'receipt replay',verifiedBalance:null,status:'header_observed_not_consensus_verified',proof:'not attempted'} as Record<string,unknown>
try{
 const p=await reader.read('eth_getProof',['0x4200000000000000000000000000000000000016',[],h.number]) as Record<string,unknown>
 result.proof='received_unverified';result.proofNodes=(p.accountProof as unknown[])?.length
}catch(e){result.proof='unavailable';result.error=String(e)}
console.log(JSON.stringify(result))
