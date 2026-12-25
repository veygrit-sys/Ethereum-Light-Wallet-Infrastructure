import {TRANSFER} from './receipts.mjs';

export const addr=n=>'0x'+BigInt(n).toString(16).padStart(40,'0');
export const hash=n=>'0x'+BigInt(n).toString(16).padStart(64,'0');
const topic=n=>hash(n);
export const qty=n=>'0x'+BigInt(n).toString(16);

export function receipt({id=5, block=6, height=7, logs=[{to:15, amount:100}]}={}) {
  const base={transactionHash:hash(id),blockHash:hash(block),
    blockNumber:qty(height),transactionIndex:'0x0'};
  return {...base,status:'0x1',type:'0x2',logs:logs.map(({to,amount,from=11,index=0,removed=false})=>({
    ...base, address:addr(14),topics:[TRANSFER,topic(from),topic(to)],
    data:topic(amount),logIndex:qty(index),removed
  }))};
}
