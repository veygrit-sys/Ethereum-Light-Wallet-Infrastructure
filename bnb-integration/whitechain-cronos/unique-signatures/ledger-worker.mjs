import {workerData,parentPort} from 'node:worker_threads'
import {openCompactLedger} from './compact-ledger.mjs'
try{const l=openCompactLedger(workerData.file);try{parentPort.postMessage({results:l.reserveBatch(workerData.p,workerData.rows,100)})}finally{l.close()}}catch(e){parentPort.postMessage({error:String(e)})}
