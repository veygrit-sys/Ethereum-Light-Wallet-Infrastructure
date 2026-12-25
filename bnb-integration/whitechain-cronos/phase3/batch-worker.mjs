import {parentPort,workerData} from 'node:worker_threads'
import {openBatchLedger} from './batch-ledger.mjs'
const {p,rows,file}=workerData,l=openBatchLedger(file)
try{parentPort.postMessage(l.reserveBatch(p,rows,100))}finally{l.close()}
