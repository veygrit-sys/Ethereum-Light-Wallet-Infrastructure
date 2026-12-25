// Atomic chunk reservation; same per-row results on successful valid chunks as phase2.
// A malformed/conflicting row rolls back the entire chunk. Acknowledgements only after COMMIT.
import {DatabaseSync} from 'node:sqlite'
import {createHash} from 'node:crypto'
const max=(1n<<256n)-1n
const am=x=>{if(typeof x!=='string'||x.trim()!==x||! /^(0|[1-9][0-9]{0,77})$/.test(x)||BigInt(x)>max)throw Error('amount');return BigInt(x)}
const address=x=>typeof x==='string'&&x.trim()===x&&/^0x[0-9a-f]{40}$/.test(x)
const nonce=x=>typeof x==='string'&&x.trim()===x&&/^0x[0-9a-f]{64}$/.test(x)
const id=x=>typeof x==='string'&&x.trim()===x&&/^[a-zA-Z0-9_.:-]{1,128}$/.test(x)
export function openBatchLedger(file){
 const db=new DatabaseSync(file)
 db.exec("PRAGMA busy_timeout=10000; PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; CREATE TABLE IF NOT EXISTS budgets (scope TEXT PRIMARY KEY, config TEXT NOT NULL, remaining TEXT NOT NULL); CREATE TABLE IF NOT EXISTS reservations (noncekey TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, scope TEXT NOT NULL, amount TEXT NOT NULL, remaining TEXT NOT NULL);")
 const get=db.prepare('SELECT * FROM budgets WHERE scope=?'),init=db.prepare('INSERT INTO budgets VALUES(?,?,?)'),update=db.prepare('UPDATE budgets SET remaining=? WHERE scope=?'),lookup=db.prepare('SELECT * FROM reservations WHERE noncekey=?'),insert=db.prepare('INSERT INTO reservations VALUES(?,?,?,?,?)')
 function reserveBatch(p,rows,now){
  if(!p||![25,338].includes(p.chain)||!address(p.asset)||!address(p.agent)||!id(p.revision)||!Array.isArray(p.recipients)||!p.recipients.length||p.recipients.length>1024||!p.recipients.every(address)||p.revoked!==false||!Number.isSafeInteger(now)||!Number.isSafeInteger(p.from)||!Number.isSafeInteger(p.until)||p.from<0||now<p.from||now>=p.until||!Array.isArray(rows)||rows.length<1||rows.length>1024)throw Error('policy or batch')
  const limit=am(p.limit),single=am(p.single),recipients=new Set(p.recipients)
  const scope=JSON.stringify([p.chain,p.asset,p.agent]),config=JSON.stringify([p.revision,p.limit,p.single,p.from,p.until,[...recipients].sort()])
  db.exec('BEGIN IMMEDIATE')
  try{
   let b=get.get(scope);if(!b){init.run(scope,config,String(limit));b=get.get(scope)}
   if(b.config!==config)throw Error('policy changed; explicit migration required')
   let left=BigInt(b.remaining),out=[]
   for(const r of rows){
    if(!r||r.chain!==p.chain||r.asset!==p.asset||r.agent!==p.agent||r.revision!==p.revision||!recipients.has(r.recipient)||!nonce(r.nonce))throw Error('scope')
    const n=am(r.units);if(n===0n||n>single)throw Error('single')
    const nk=JSON.stringify([p.chain,p.asset,p.agent,r.nonce])
    const fp=createHash('sha256').update(JSON.stringify([scope,r.revision,r.recipient,r.units,r.nonce])).digest('hex')
    const existing=lookup.get(nk)
    if(existing){if(existing.fingerprint!==fp)throw Error('nonce conflict');out.push({status:'duplicate',action:false,remaining:existing.remaining});continue}
    if(n>left){out.push({status:'budget_rejected',action:false,remaining:String(left)});continue}
    left-=n;const remain=String(left);insert.run(nk,fp,scope,String(n),remain);out.push({status:'reserved_local_only',action:false,remaining:remain})
   }
   update.run(String(left),scope);db.exec('COMMIT');return out
  }catch(e){db.exec('ROLLBACK');throw e}
 }
 return {reserveBatch,close:()=>db.close()}
}
