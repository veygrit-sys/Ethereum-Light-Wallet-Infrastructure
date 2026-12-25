// All signatures checked before durable local reservation. No API calls or settlement.
import {verifyBatch} from './verify-batch.mjs'
import {openFastLedger} from './ledger-fast.mjs'
import {openBatchLedger} from '../phase3/batch-ledger.mjs'
export function runLocalSDK(input,file,mode='native',onMetrics=()=>{}){
 if(!['native','reference'].includes(mode)||!input||!Array.isArray(input.envelopes))throw Error('SDK input')
 const verified=verifyBatch(input.envelopes,input.policy,input.now,input.domain,mode,onMetrics)
 const ledger=mode==='native'?openFastLedger(file):openBatchLedger(file)
 try{
  const reserved=ledger.reserveBatch(input.policy,verified.map(r=>r.row),input.now)
  return {results:reserved.map((r,i)=>({...r,verification:verified[i].verification,digest:verified[i].digest,action:false})),settlement:false}
 }finally{ledger.close()}
}
