// Deliberately independent sequential model for the finite sandbox contract.
function fixture(chain,kind,n,ids='decimal',fault='all',custom=null) {
  if (![56,204].includes(chain)||!Number.isInteger(n)||n<2||n>100000) throw Error('Choose 2 to 100,000 rows.')
  if(custom && (!Array.isArray(custom)||custom.length!==n||custom.some(x=>!Number.isInteger(x)||x<1||x>97))) throw Error('Use a JSON array of integers from 1 to 97.')
  const amounts=custom||Array.from({length:n},(_,i)=>kind==='unit'?1:1+(43*i)%97)
  const take=fault==='half'?Math.floor(n/2):fault==='late'?n-1:n
  const limit=String(amounts.slice(0,take).reduce((a,b)=>a+b,0))
  const p={chain,asset:'0x'+'1'.repeat(40),agent:'a',version:'v1',from:0,until:100,revoked:false,limit,single:'97',recipients:['m']}
  const rows=amounts.map((u,i)=>({...p,id:(ids==='decimal'?'':'invoice-')+i,recipient:'m',units:String(u)}))
  if(fault==='duplicate')rows[n-1].id=rows[0].id
  if(fault==='wrong')rows[n-1].chain=chain===56?204:56
  return {p,rows}
}
function reference(p,rows) {
  let left=BigInt(p.limit)
  const results=[],reserved=[],accepted=new Set()
  for(const r of rows){
    let reason
    if(accepted.has(r.id))reason='replay'
    else if(['chain','asset','agent','version'].some(k=>r[k]!==p[k]))reason='scope_or_expiry'
    else if(!p.recipients.includes(r.recipient)||!r.id||r.id.length>256||!/^(0|[1-9]\d*)$/.test(r.units)||BigInt(r.units)>=2n**256n)reason='policy'
    else if(!BigInt(r.units)||BigInt(r.units)>BigInt(p.single)||BigInt(r.units)>left)reason='budget'
    if(reason)results.push({state:'hold',reason,action:false})
    else{
      left-=BigInt(r.units)
      accepted.add(r.id)
      reserved.push(r)
      results.push({state:'within_declared_budget',remaining:String(left),action:false})
    }
  }
  return {results,reserved}
}
function compare(a,b){
  if(a.results.length!==b.results.length||a.reserved.length!==b.reserved.length)throw Error('Length mismatch')
  for(let i=0;i<a.results.length;i++){
    const x=a.results[i],y=b.results[i]
    if(x.state!==y.state||x.reason!==y.reason||x.remaining!==y.remaining||y.action!==false||a.reserved[i]!==b.reserved[i])throw Error('Mismatch at row '+(i+1))
  }
}
if(typeof module!=='undefined')module.exports={fixture,reference,compare}
