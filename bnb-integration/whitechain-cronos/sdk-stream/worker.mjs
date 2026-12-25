import {parentPort,workerData} from 'node:worker_threads'
const {openStreamLedger}=await import(process.env.SDK_LAZY==='1'?'./ledger-lazy.mjs':'./ledger.mjs')
try{const {file,p,rows}=workerData,l=openStreamLedger(file);try{parentPort.postMessage({results:l.reserveBatch(p,rows,100)})}finally{l.close()}}catch(e){parentPort.postMessage({error:String(e)})}
