// Offline JSON-RPC receipt adapter. An RPC observation does not establish canonical inclusion.
export const TRANSFER='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef';
const word = x => typeof x==='string' && /^0x[0-9a-f]{64}$/i.test(x);
const address = x => typeof x==='string' && /^0x[0-9a-f]{40}$/i.test(x);
const quantity = x => typeof x==='string' && /^0x(?:0|[1-9a-f][0-9a-f]*)$/i.test(x);
const indexedAddress = x => word(x) && /^0x0{24}/i.test(x);
const hex = x => x.toLowerCase();

export function decode({chain, tx, receipt}) {
  if (![56,204].includes(chain) || !word(tx)) return {state:'invalid',reason:'scope'};
  if (receipt===null) return {state:'pending',reason:'missing_receipt'};
  const r=receipt;
  if (!r || !word(r.transactionHash) || hex(r.transactionHash)!==hex(tx) ||
      !word(r.blockHash) || !quantity(r.blockNumber) || !quantity(r.transactionIndex) ||
      !['0x0','0x1'].includes(r.status) || !Array.isArray(r.logs))
    return {state:'invalid',reason:'receipt_fields'};
  const at={chain,tx:hex(tx),block:hex(r.blockHash),height:hex(r.blockNumber),
    transactionIndex:hex(r.transactionIndex)};
  if (r.status==='0x0') {
    if (r.logs.length) return {state:'invalid',reason:'failed_receipt_has_logs'};
    return {state:'failed',...at,events:[]};
  }
  const events=[],seen=new Set();
  for (const log of r.logs) {
    if (!log || !Array.isArray(log.topics) || !log.topics.every(word))
      return {state:'invalid',reason:'log_topics'};
    if (log.topics[0]?.toLowerCase()!==TRANSFER) continue;
    if (log.topics.length===4 && log.data==='0x') continue; // ERC-721-shaped: outside this adapter.
    if (log.topics.length!==3 || !indexedAddress(log.topics[1]) ||
        !indexedAddress(log.topics[2]) || !word(log.data) || !address(log.address) ||
        !word(log.transactionHash) || hex(log.transactionHash)!==at.tx ||
        !word(log.blockHash) || hex(log.blockHash)!==at.block ||
        !quantity(log.blockNumber) || hex(log.blockNumber)!==at.height ||
        !quantity(log.transactionIndex) || hex(log.transactionIndex)!==at.transactionIndex ||
        !quantity(log.logIndex) || typeof log.removed!=='boolean')
      return {state:'invalid',reason:'transfer_fields'};
    const index=BigInt(log.logIndex);
    if (index>BigInt(Number.MAX_SAFE_INTEGER) || seen.has(index))
      return {state:'invalid',reason:'log_index'};
    seen.add(index);
    const units=BigInt(log.data);
    if (units===0n) continue; // Valid transfer, outside the positive-invoice matching rule.
    events.push({chain, tx:at.tx, log:Number(index), status:log.removed?'removed':'observed',
      token:hex(log.address),from:'0x'+hex(log.topics[1]).slice(-40),
      to:'0x'+hex(log.topics[2]).slice(-40),units:String(units)});
  }
  events.sort((a,b)=>a.log-b.log);
  return {state:'observed',...at,events};
}

export function compareProviders(chain, tx, expectedGroups, samples) {
  if (!Array.isArray(expectedGroups) || expectedGroups.length<2 ||
      new Set(expectedGroups).size!==expectedGroups.length ||
      expectedGroups.some(x=>typeof x!=='string'||!x))
    return {state:'hold',reason:'source_plan'};
  const wanted=new Set(expectedGroups), groups=new Map();
  for (const row of samples) {
    if (!row || !wanted.has(row.group)) return {state:'hold',reason:'unknown_source'};
    const out=decode({chain,tx,receipt:row.receipt});
    if (out.state==='invalid') return {state:'hold',reason:out.reason};
    if (out.state==='pending') return {state:'hold',reason:'missing_receipt'};
    const prior=groups.get(row.group);
    if (prior && JSON.stringify(prior)!==JSON.stringify(out))
      return {state:'hold',reason:'source_conflict'};
    groups.set(row.group,out);
  }
  if (groups.size!==wanted.size) return {state:'hold',reason:'missing_independent_group'};
  const rows=[...groups.values()], first=rows[0];
  if (rows.some(x=>x.height!==first.height)) return {state:'hold',reason:'height_mismatch'};
  if (rows.some(x=>x.block!==first.block)) return {state:'hold',reason:'block_mismatch'};
  if (rows.some(x=>JSON.stringify(x)!==JSON.stringify(first)))
    return {state:'hold',reason:'content_mismatch'};
  if (first.state==='failed') return {state:'hold',reason:'failed_receipt'};
  return {state:'observed_agreement',evidence:'rpc_observed',eventCount:first.events.length,verified:false};
}
