// Experimental schema-compatible local ledger. FULL WAL, atomic batch, durable replay.
import {DatabaseSync} from 'node:sqlite'
import {createHash} from 'node:crypto'
const max=(1n<<256n)-1n, safe=BigInt(Number.MAX_SAFE_INTEGER)
const amt=x=>{if(typeof x!=='string'||x.trim()!==x||!/^(0|[1-9][0-9]{0,77})$/.test(x)||BigInt(x)>max)throw Error('amount');return BigInt(x)}
const addr=x=>typeof x==='string'&&x.trim()===x&&/^0x[0-9a-f]{40}$/.test(x)
const nonce=x=>typeof x==='string'&&x.trim()===x&&/^0x[0-9a-f]{64}$/.test(x)
const id=x=>typeof x==='string'&&x.trim()===x&&/^[a-zA-Z0-9_.:-]{1,128}$/.test(x)
export function openStreamLedger(file){
 const db=new DatabaseSync(file)
 db.exec("PRAGMA busy_timeout=10000; PRAGMA journal_mode=WAL; PRAGMA synchronous=FULL; CREATE TABLE IF NOT EXISTS budgets (scope TEXT PRIMARY KEY, config TEXT NOT NULL, remaining TEXT NOT NULL); CREATE TABLE IF NOT EXISTS reservations (noncekey TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, scope TEXT NOT NULL, amount TEXT NOT NULL, remaining TEXT NOT NULL);")
 const get=db.prepare('SELECT * FROM budgets WHERE scope=?'),init=db.prepare('INSERT INTO budgets VALUES(?,?,?)'),update=db.prepare('UPDATE budgets SET remaining=? WHERE scope=?'),lookup=db.prepare('SELECT fingerprint,remaining FROM reservations WHERE noncekey=?'),insert=db.prepare('INSERT INTO reservations VALUES(?,?,?,?,?)')
 const stmts=new Map()
 const multi=(n)=>{if(!stmts.has(n)){if(stmts.size>=8)stmts.clear();stmts.set(n,db.prepare('INSERT INTO reservations VALUES '+Array(n).fill('(?,?,?,?,?)').join(',')))}return stmts.get(n)}
 function reserveBatch(p,rows,now){
  if(!p||![25,338].includes(p.chain)||!addr(p.asset)||!addr(p.agent)||!id(p.revision)||!Array.isArray(p.recipients)||!p.recipients.length||p.recipients.length>1024||!p.recipients.every(addr)||p.revoked!==false||!Number.isSafeInteger(now)||!Number.isSafeInteger(p.from)||!Number.isSafeInteger(p.until)||p.from<0||now<p.from||now>=p.until||!Array.isArray(rows)||rows.length<1||rows.length>1024)throw Error('policy or batch')
  const limit=amt(p.limit),single=amt(p.single),recipients=new Set(p.recipients),scope=JSON.stringify([p.chain,p.asset,p.agent]),config=JSON.stringify([p.revision,p.limit,p.single,p.from,p.until,[...recipients].sort()])
  const narrow=limit<=safe&&single<=safe, prefix=scope.slice(0,-1)+',', fpPrefix='['+JSON.stringify(scope)+','+JSON.stringify(p.revision)+','
  // Fixed schema strings are canonical JSON; validated addresses, nonce, decimal amount contain no escapes.
  db.exec('BEGIN IMMEDIATE')
  try{
   let b=get.get(scope);if(!b){init.run(scope,config,String(limit));b=get.get(scope)}
   if(b.config!==config)throw Error('policy changed; explicit migration required')
   const current=amt(b.remaining);if(current>limit)throw Error('invalid stored remaining')
   let left=narrow?Number(current):current,out=[],pending=[],known=new Map(), changed=false
   for(const r of rows){
    if(!r||r.chain!==p.chain||r.asset!==p.asset||r.agent!==p.agent||r.revision!==p.revision||!recipients.has(r.recipient)||!nonce(r.nonce))throw Error('scope')
    const n=amt(r.units);if(n===0n||n>single)throw Error('single')
    const m=narrow?Number(n):n,nk=prefix+'"'+r.nonce+'"]';const fingerprint=()=>createHash('sha256').update(fpPrefix+'"'+r.recipient+'","'+r.units+'","'+r.nonce+'"]').digest('hex')
    const old=known.get(nk)||lookup.get(nk)
    if(old){if(old.fingerprint!==fingerprint())throw Error('nonce conflict');out.push({status:'duplicate',action:false,remaining:old.remaining});continue}
    if(m>left){out.push({status:'budget_rejected',action:false,remaining:String(left)});continue}
    left-=m;changed=true;const remaining=String(left),fp=fingerprint()
    pending.push(nk,fp,scope,r.units,remaining);known.set(nk,{fingerprint:fp,remaining})
    out.push({status:'reserved_local_only',action:false,remaining})
    if(pending.length===5*128){multi(128).run(...pending);pending=[]}
   }
   if(pending.length){if(pending.length===5)insert.run(...pending);else multi(pending.length/5).run(...pending)}
   if(changed)update.run(String(left),scope)
   db.exec('COMMIT');return out
  }catch(e){db.exec('ROLLBACK');throw e}
 }
 return {reserveBatch,close:()=>db.close()}
}
