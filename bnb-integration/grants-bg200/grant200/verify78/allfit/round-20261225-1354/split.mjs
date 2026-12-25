// Same experimental detailed contract as allfit/compact.mjs.
// The speculative path builds every decision and balance inside the call.
import { detailed as fallback } from '../compact.mjs'

const validText = value => typeof value === 'string' && value.length > 0 &&
  value.length <= 256 && !value.includes('|')
const small = value => typeof value === 'string' && value.length <= 15 &&
  /^(0|[1-9][0-9]*)$/.test(value)

export function review(p, rows, time) {
  if (!p || !Array.isArray(rows) || !small(p.limit) || !small(p.single) ||
      (p.chain !== 56 && p.chain !== 204) || !validText(p.asset) ||
      !validText(p.agent) || !validText(p.version) || p.revoked !== false ||
      !Number.isSafeInteger(time) || !Number.isSafeInteger(p.from) ||
      !Number.isSafeInteger(p.until) || p.from < 0 || time < p.from || time >= p.until ||
      !Array.isArray(p.recipients) || p.recipients.length !== 1) {
    return fallback(p, rows, time)
  }
  const recipient = p.recipients[0]
  if (typeof recipient !== 'string' || recipient.length === 0 || recipient.length > 256) {
    return fallback(p, rows, time)
  }
  const chain = p.chain, asset = p.asset, agent = p.agent, version = p.version
  const single = Number(p.single), count = rows.length, balances = new Float64Array(count)
  let left = Number(p.limit)
  let previous = '', previousLength = 0
  for (let i = 0; i < count; i++) {
    const row = rows[i]
    const id = row.id
    if (row.chain !== chain || row.asset !== asset || row.agent !== agent ||
        row.version !== version || row.recipient !== recipient || typeof id !== 'string') {
      return fallback(p, rows, time)
    }
    const length = id.length
    if (length > 256 || length < previousLength ||
        (length === previousLength && id <= previous)) {
      return fallback(p, rows, time)
    }
    const units = row.units
    if (typeof units !== 'string') return fallback(p, rows, time)
    let amount = units.charCodeAt(0) - 48
    if (!(amount >= 1 && amount <= 9)) return fallback(p, rows, time)
    if (units.length !== 1) {
      if (units.length !== 2) return fallback(p, rows, time)
      const digit = units.charCodeAt(1) - 48
      if (!(digit >= 0 && digit <= 9)) return fallback(p, rows, time)
      amount = amount * 10 + digit
    }
    if (amount > single || amount > left) return fallback(p, rows, time)
    previous = id
    previousLength = length
    left -= amount
    balances[i] = left
  }
  const results = new Array(count)
  for (let i = 0; i < count; i++) {
    results[i] = {state: 'within_declared_budget', remaining: '' + balances[i], action: false}
  }
  return {results, reserved: rows.slice()}
}
