// Independent Bernoulli demand. A request always sends, an idle sends with probability cover.
function privacy(lo,hi,n,e){
 if(!(lo>0&&lo<hi&&hi<1&&Number.isInteger(n)&&n>=1&&n<=256&&e>=0&&e<=1))throw Error('Require 0 < lower < upper < 1, 1–256 slots and budget 0–1.')
 function law(p){
  const v=new Float64Array(n+1);v[0]=1
  for(let t=1;t<=n;t++)for(let j=t;j>=0;j--)v[j]=v[j]*(1-p)+(j?v[j-1]*p:0)
  return v
 }
 function tv(skip){
  const a=law(skip*(1-lo)),b=law(skip*(1-hi))
  return a.reduce((s,x,i)=>s+Math.abs(x-b[i]),0)/2
 }
 let l=0,r=1
 if(e>=tv(1))l=1
 else if(e>0)for(let i=0;i<45;i++){
  const m=(l+r)/2
  if(tv(m)<=e)l=m
  else r=m
 }
 return {cover:1-l,tv:tv(l),saved:l*(1-hi),low:law(l*(1-lo)),high:law(l*(1-hi))}
}
