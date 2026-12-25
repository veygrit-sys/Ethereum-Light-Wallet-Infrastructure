import {parentPort,workerData} from 'node:worker_threads'
import {openFastLedger} from './ledger-fast.mjs'
try{
 const {file,policy,rows}=workerData,l=openFastLedger(file)
 try{parentPort.postMessage({results:l.reserveBatch(policy,rows,100)})}finally{l.close()}
}catch(e){parentPort.postMessage({error:String(e)})}
