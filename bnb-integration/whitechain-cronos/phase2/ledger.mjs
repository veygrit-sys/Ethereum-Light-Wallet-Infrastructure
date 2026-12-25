// Research reservation ledger. Transactional local accounting only; never settles payments.
import {DatabaseSync} from 'node:sqlite'
import {createHash} from 'node:crypto'
const max=(1n<<256n)-1n
const amount=x=>{if(typeof x!=='string'||! /^(0|[1-9][0-9]{0,77})$/.test(x)||x.trim()!==x||BigInt(x)>max)throw Error('amount');return BigInt(x)}
const address=x=>typeof x==='string'&&/^0x[0-9a-f]{40}$/.test(x)&&x.trim()===x
const nonce=x=>typeof x==='string'&&/^0x[0-9a-f]{64}$/.test(x)&&x.trim()===x
const id=x=>typeof x==='string'&&/^[a-zA-Z0-9_.:-]{1,128}$/.test(x)&&x.trim()===x
export function openLedger(file){
 const db=new DatabaseSync(file)
 db.exec("PRAGMA busy_timeout=10000; PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; CREATE TABLE IF NOT EXISTS budgets (scope TEXT PRIMARY KEY, config TEXT NOT NULL, remaining TEXT NOT NULL); CREATE TABLE IF NOT EXISTS reservations (noncekey TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, scope TEXT NOT NULL, amount TEXT NOT NULL, remaining TEXT NOT NULL);")
 const getBudget=db.prepare('SELECT * FROM budgets WHERE scope=?'), newBudget=db.prepare('INSERT INTO budgets VALUES(?,?,?)'), update=db.prepare('UPDATE budgets SET remaining=? WHERE scope=?'), lookup=db.prepare('SELECT * FROM reservations WHERE noncekey=?'), insert=db.prepare('INSERT INTO reservations VALUES(?,?,?,?,?)')
 function reserve(p,r,now){
  if(!p||!r||![25,338].includes(p.chain)||!address(p.asset)||!address(p.agent)||!id(p.revision)||!Array.isArray(p.recipients)||!p.recipients.length||p.recipients.length>1024||!p.recipients.every(address)||p.revoked!==false||!Number.isSafeInteger(now)||!Number.isSafeInteger(p.from)||!Number.isSafeInteger(p.until)||p.from<0||now<p.from||now>=p.until)throw Error('policy')
  if(r.chain!==p.chain||r.asset!==p.asset||r.agent!==p.agent||r.revision!==p.revision||!p.recipients.includes(r.recipient)||!nonce(r.nonce))throw Error('scope')
  const n=amount(r.units), limit=amount(p.limit),single=amount(p.single)
  if(n===0n||n>single)throw Error('single')
  // One immutable budget per chain/asset/payer in this experiment. Revision cannot silently reset balance.
  const scope=JSON.stringify([p.chain,p.asset,p.agent]),config=JSON.stringify([p.revision,p.limit,p.single,p.from,p.until,[...new Set(p.recipients)].sort()])
  const nk=JSON.stringify([p.chain,p.asset,p.agent,r.nonce])
  const fp=createHash('sha256').update(JSON.stringify([scope,r.revision,r.recipient,r.units,r.nonce])).digest('hex')
  db.exec('BEGIN IMMEDIATE')
  try {
   let b=getBudget.get(scope)
   if(!b){newBudget.run(scope,config,String(limit));b=getBudget.get(scope)}
   if(b.config!==config)throw Error('policy changed; explicit migration required')
   const existing=lookup.get(nk)
   if(existing){if(existing.fingerprint!==fp)throw Error('nonce conflict');db.exec('COMMIT');return {status:'duplicate',action:false,remaining:existing.remaining}}
   const left=BigInt(b.remaining)
   if(n>left){db.exec('COMMIT');return {status:'budget_rejected',action:false,remaining:String(left)}}
   const remain=String(left-n)
   insert.run(nk,fp,scope,String(n),remain);update.run(remain,scope);db.exec('COMMIT')
   return {status:'reserved_local_only',action:false,remaining:remain}
  }catch(e){db.exec('ROLLBACK');throw e}
 }
 return {reserve,close:()=>db.close()}
}
