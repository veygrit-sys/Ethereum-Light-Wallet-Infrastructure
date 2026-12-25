import {spawnSync} from 'node:child_process'
import {writeFileSync} from 'node:fs'
import {cpus} from 'node:os'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const varied=process.argv[2]==='varied'
const reps=12, methods=['upstream','local','optimized']
const orders=['012','210','120','021','201','102']
const rows=[],summary=[]
for(const n of [1000,100000]){
 let digest,comparisons=0,differences=0,referenceErrors=0
 for(let rep=0;rep<reps;rep++){
  const vectors=[]
  for(const index of orders[rep%6]){
   const method=methods[Number(index)]
   const child=spawnSync(process.execPath,['sample.mjs',method,String(n),varied?'varied':'unit'],{encoding:'utf8'})
   assert.equal(child.status,0,child.stderr)
   const {vector,...r}=JSON.parse(child.stdout)
   const v=Buffer.from(vector,'base64')
   assert.equal(v.length,n);assert.equal(r.method,method);assert.equal(r.n,n)
   let mismatches=0
   for(let i=0;i<n;i++)if(v[i]!==Number(varied||i<n/2))mismatches++
   referenceErrors+=mismatches
   rows.push({rep,order:vectors.length,...r,mismatches})
   vectors.push(v)
  }
  for(let i=0;i<n;i++)if(vectors[0][i]!==vectors[1][i]||vectors[0][i]!==vectors[2][i])differences++
  digest=createHash('sha256').update(vectors[0]).digest('hex')
  comparisons+=n
 }
 assert.equal(differences,0)
 assert.equal(referenceErrors,0)
 const stats={}
 for(const method of methods){
  const s=rows.filter(r=>r.n===n&&r.method===method)
  const elapsed=s.map(r=>r.ms).sort((a,b)=>a-b)
  stats[method]={medianMs:(elapsed[reps/2-1]+elapsed[reps/2])/2,p95Ms:elapsed[Math.ceil(.95*reps)-1],maxRSSKiB:Math.max(...s.map(r=>r.peakKiB))}
 }
 summary.push({n,comparisons,differences,referenceErrors,verdictSha256:digest,stats,medianLocalOverUpstream:stats.local.medianMs/stats.upstream.medianMs,medianOptimizedOverUpstream:stats.optimized.medianMs/stats.upstream.medianMs})
}
const env={node:process.version,arch:process.arch,platform:process.platform,cpu:cpus()[0]?.model,reps}
writeFileSync(varied?'varied.json':'timings.json',JSON.stringify({env,summary,rows})+'\n')
console.log(JSON.stringify(summary,null,2))
