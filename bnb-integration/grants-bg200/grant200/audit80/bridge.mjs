import {projectBalance} from './cas.mjs'
import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
const {receipt,addr}=await import(pathToFileURL(resolve(process.env.RECEIPT_DIR,'fixture.mjs')))
export function view(chain,bill,rec,meta){
 const log=rec.logs?.[0]
 if(chain!==bill.chain||chain!==meta.chain||bill.token!==meta.token||rec.status!=='0x1'||rec.logs.length!==1||log.removed!==false||log.address!==bill.token||log.blockHash!==rec.blockHash||meta.block!==rec.blockHash||log.topics.length!==3||log.topics[0]!=='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'||log.topics[2]!=='0x'+bill.to.slice(2).padStart(64,'0')||!/^0x[0-9a-f]{64}$/.test(log.data)||BigInt(log.data).toString()!==bill.units)return {state:'hold'}
 return projectBalance({...meta,raw:BigInt(log.data)})
}
const rec=receipt({logs:[{to:15,amount:3}]}), bill={chain:56,token:addr(14),to:addr(15),units:'3'}
const meta={chain:56,token:bill.token,variant:'Asset',registryActive:true,block:rec.blockHash,multiplierBlock:rec.blockHash,multiplier:1500000000000000000n}
assert.equal(view(56,bill,rec,meta).ui,'4')
for(const p of [{units:'4'},{chain:204},{token:addr(16)},{to:addr(12)}])assert.equal(view(56,{...bill,...p},rec,meta).state,'hold')
console.log('5 fixture views OK')
