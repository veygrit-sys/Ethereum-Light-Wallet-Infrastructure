// Offline, local budget classification only. No authentication, signing, settlement or x402 protocol implementation.
import { reserveBatch } from '../../lab/sdk.js'
const MAX = (1n << 256n) - 1n
const LIM32 = 0xffffffffn
const addr = x => typeof x === 'string' && x === x.trim() && /^0x[0-9a-f]{40}$/.test(x)
const label = x => typeof x === 'string' && x === x.trim() && /^[A-Za-z0-9_.:-]{1,128}$/.test(x)
function units(x) {
  if (typeof x !== 'string' || x !== x.trim() || !/^(0|[1-9][0-9]{0,77})$/.test(x)) throw Error('invalid units')
  const n = BigInt(x)
  if (n > MAX) throw Error('uint256 overflow')
  return n
}
export function preflight(policy, rows, now, engine = 'wasm') {
  if (!policy || ![25,338].includes(policy.chain) || !addr(policy.asset) ||
      !addr(policy.agent) || !label(policy.revision) || policy.revoked !== false ||
      !Number.isSafeInteger(now) || !Number.isSafeInteger(policy.from) ||
      !Number.isSafeInteger(policy.until) || policy.from < 0 ||
      now < policy.from || now >= policy.until ||
      !Array.isArray(policy.recipients) || policy.recipients.length < 1 ||
      policy.recipients.length > 1024 || !policy.recipients.every(addr) ||
      !Array.isArray(rows) || rows.length > 1000000 ||
      !['ts','wasm'].includes(engine)) throw Error('invalid policy or scope')
  const total = units(policy.limit), single = units(policy.single)
  const recipients = new Set(policy.recipients)
  const counts = new Map()
  for (const row of rows) if (row && label(row.id))
    counts.set(row.id, (counts.get(row.id) ?? 0) + 1)
  const accepted = [], result = Array(rows.length)
  for (let i=0;i<rows.length;i++) {
    const row = rows[i]
    const fail = reason => { result[i] = {status:reason, action:false} }
    if (!row || !label(row.id)) { fail('invalid_id'); continue }
    if (counts.get(row.id) !== 1) { fail('duplicate_id'); continue }
    if (row.chain !== policy.chain || row.asset !== policy.asset ||
        row.agent !== policy.agent || row.revision !== policy.revision ||
        !recipients.has(row.recipient)) { fail('scope_mismatch'); continue }
    let amount
    try { amount=units(row.units) } catch { fail('invalid_units'); continue }
    if (amount === 0n || amount > single) { fail('single_limit'); continue }
    accepted.push({i, amount, asset:policy.asset, units:row.units})
  }
  // Dispatch to existing bounded engine only if every argument fits. Never truncate.
  const fast = total <= LIM32 && accepted.every(r => r.amount <= LIM32)
  const flags = fast ? reserveBatch(policy.asset, policy.limit, accepted, engine) : null
  let remaining = total
  for (let j=0;j<accepted.length;j++) {
    const {i,amount}=accepted[j]
    const within = flags ? flags[j] === 1 : amount <= remaining
    if (within) remaining -= amount
    result[i] = {status: within ? 'within_declared_budget' : 'batch_limit', action:false}
  }
  return {results:result,remaining:String(remaining),kernel:fast?engine:'bigint'}
}
