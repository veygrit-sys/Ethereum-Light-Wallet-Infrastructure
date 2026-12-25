import {visible,canonical,hold} from '../round1/core.mjs'
// Validated flat JSON histories only. Compare the actual content on ties.
export function indexed(rows,cutoff){
 const best=new Map(),ties=new Set()
 for(const r of visible(rows,cutoff)){
  const p=best.get(r.key)
  if(!p||r.known>p.known){best.set(r.key,r);ties.delete(r.key)}
  else if(r.known===p.known&&canonical(r)!==canonical(p))ties.add(r.key)
 }
 return ties.size?hold('conflict'):[...best.values()].sort((a,b)=>a.key<b.key?-1:a.key>b.key?1:0)
}
