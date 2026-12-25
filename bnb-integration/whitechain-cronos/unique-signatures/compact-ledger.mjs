// New experimental DB schema, not a migration. Exact tuple comparison replaces hash fingerprint.
// Same atomic batch, FULL WAL, historical remaining and immutable policy. Local reservations only.
import {DatabaseSync} from 'node:sqlite'
const max=(1n<<256n)-1n,safe=BigInt(Number.MAX_SAFE_INTEGER)
const addr=x=>typeof x==='string'&&x.trim()===x&&/^0x[0-9a-f]{40}$/.test(x)
const nonce=x=>typeof x==='string'&&x.trim()===x&&/^0x[0-9a-f]{64}$/.test(x)
const id=x=>typeof x==='string'&&x.trim()===x&&/^[a-zA-Z0-9_.:-]{1,128}$/.test(x)
function amt(x){if(typeof x!=='string'||x.trim()!==x||!/^(0|[1-9][0-9]{0,77})$/.test(x))throw Error('amount');const n=BigInt(x);if(n>max)throw Error('amount');return n}
export function openCompactLedger(file){
 const db=new DatabaseSync(file)
 db.exec('PRAGMA busy_timeout=10000; PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; CREATE TABLE IF NOT EXISTS compact_budgets (id INTEGER PRIMARY KEY,scope TEXT UNIQUE NOT NULL,config TEXT NOT NULL,remaining TEXT NOT NULL); CREATE TABLE IF NOT EXISTS compact_reservations (scope_id INTEGER NOT NULL,nonce BLOB NOT NULL,recipient TEXT NOT NULL,amount TEXT NOT NULL,remaining TEXT NOT NULL,PRIMARY KEY(scope_id,nonce)) WITHOUT ROWID;')
 const get=db.prepare('SELECT id,config,remaining FROM compact_budgets WHERE scope=?'),init=db.prepare('INSERT INTO compact_budgets(scope,config,remaining) VALUES(?,?,?)'),upd=db.prepare('UPDATE compact_budgets SET remaining=? WHERE id=?'),look=db.prepare('SELECT recipient,amount,remaining FROM compact_reservations WHERE scope_id=? AND nonce=?'),ins=db.prepare('INSERT INTO compact_reservations VALUES(?,?,?,?,?)')
 function reserveBatch(p,rows,now){
  if(!p||![25,338].includes(p.chain)||!addr(p.asset)||!addr(p.agent)||!id(p.revision)||!Array.isArray(p.recipients)||!p.recipients.length||p.recipients.length>1024||!p.recipients.every(addr)||p.revoked!==false||!Number.isSafeInteger(now)||!Number.isSafeInteger(p.from)||!Number.isSafeInteger(p.until)||p.from<0||now<p.from||now>=p.until||!Array.isArray(rows)||rows.length<1||rows.length>1024)throw Error('policy or batch')
  const limit=amt(p.limit),single=amt(p.single),recipients=new Set(p.recipients),scope=JSON.stringify([p.chain,p.asset,p.agent]),config=JSON.stringify([p.revision,p.limit,p.single,p.from,p.until,[...recipients].sort()]),narrow=limit<=safe&&single<=safe
  db.exec('BEGIN IMMEDIATE')
  try{
   let b=get.get(scope);if(!b){init.run(scope,config,String(limit));b=get.get(scope)}
   if(b.config!==config)throw Error('policy changed; explicit migration required')
   const current=amt(b.remaining);if(current>limit)throw Error('invalid stored remaining')
   let left=narrow?Number(current):current,changed=false,out=[]
   for(const r of rows){
    if(!r||r.chain!==p.chain||r.asset!==p.asset||r.agent!==p.agent||r.revision!==p.revision||!recipients.has(r.recipient)||!nonce(r.nonce))throw Error('scope')
    const n=amt(r.units);if(n===0n||n>single)throw Error('single')
    const key=Buffer.from(r.nonce.slice(2),'hex'),old=look.get(b.id,key)
    if(old){if(old.recipient!==r.recipient||old.amount!==r.units)throw Error('nonce conflict');out.push({status:'duplicate',action:false,remaining:old.remaining});continue}
    const k=narrow?Number(n):n
    if(k>left){out.push({status:'budget_rejected',action:false,remaining:String(left)});continue}
    left-=k;changed=true;const remaining=String(left)
    ins.run(b.id,key,r.recipient,r.units,remaining);out.push({status:'reserved_local_only',action:false,remaining})
   }
   if(changed)upd.run(String(left),b.id)
   db.exec('COMMIT');return out
  }catch(e){db.exec('ROLLBACK');throw e}
 }
 return {reserveBatch,close:()=>db.close()}
}
