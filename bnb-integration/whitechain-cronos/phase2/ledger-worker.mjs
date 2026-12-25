import {parentPort,workerData} from 'node:worker_threads'
import {openLedger} from './ledger.mjs'
const {file,policy,rows}=workerData
const l=openLedger(file)
try{parentPort.postMessage(rows.map(r=>l.reserve(policy,r,100)))}finally{l.close()}
