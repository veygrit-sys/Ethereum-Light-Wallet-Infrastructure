from itertools import product
import json,statistics,random
def lookup(rows,shared):
    cache={}; cost=0; out=[]
    for chain,height,version,acct,value,retry in rows:
        key=(chain,height,version,acct)
        if not shared or key not in cache:
            cost+=1024*(1+retry)
            cache[key]=value
        cost+=256  # per-query cover traffic
        out.append(cache[key])
    return out,cost

def recover(old,new,capacity,stage):
    if capacity<len(new) or stage<3:return old
    return new

def bounds(p,d,u,k):
    if k is None:return (0,1)
    n=p+d+u+k
    return (p/n,1-d/n) if n else None

def workloads():
    for rate,warm,retries in product([0,50,90],[0,1],[0,10]):
        count=10000-rate*100
        rows=[(i%2,10,1,i,[None,'absent',0,5][i%4],int((i*37)%100<retries)) for i in range(count)]
        seq=(rows*11)[:10000]
        yield (rate,warm,retries),seq,rows if warm else []

def batch(seq,seed,shared):
    out,c=lookup(seed+seq,shared)
    return out[len(seed):],c-lookup(seed,shared)[1]

def verify():
    records=[(n,8,v,1,val,0) for n,v,val in [(1,1,0),(2,1,None),(2,2,'absent'),(1,2,7)]]
    assert lookup(records*2,True)[0]==[0,None,'absent',7]*2
    for cap,step in product([2,3,4],range(4)):
        assert recover([1],[1,2,3],cap,step)==([1,2,3] if (cap,step) in [(3,3),(4,3)] else [1])
    tested=0
    for p,d,u,k in product(range(4),range(4),range(4),range(3)):
        vals=[(p+i+j)/(p+d+u+t) for t in range(k+1) for j in range(t+1) for i in range(u+1) if p+d+u+t]
        r=bounds(p,d,u,k)
        if vals:
            assert abs(min(vals)-r[0])<1e-10 and abs(max(vals)-r[1])<1e-10
        else:assert r is None
        tested+=1
    assert bounds(1,1,0,None)==(0,1)
    results=[]
    for key,seq,seed in workloads():
        a,x=batch(seq,seed,False); b,y=batch(seq,seed,True)
        assert a==b
        results.append([*key,x,y,round(100*(1-y/x),3)])
    # integer classifier, half-up vs floor
    def judge(x,version,missing):
        if version!=1 or missing!='reject' or x is None:return None
        return (x+1)//2>=3
    for x,v,m in product([None,0,4,5,6],[1,2],['reject','zero']):
        assert judge(x,v,m)==(None if x is None or (v,m)!=(1,'reject') else x>=5)
    def accuracy(side):
        from collections import Counter,defaultdict
        fit=defaultdict(Counter)
        def key(i):return (0,i%2) if side else (0,)
        for i in range(100):fit[key(i)][i%2]+=1
        return sum(fit[key(i)].most_common(1)[0][0]==i%2 for i in range(100,200))/100
    assert accuracy(False)==.5 and accuracy(True)==1
    return dict(B01=8,B03=12,B04=tested,B02_rate_warm_retry_raw_cached_savedPct=results,B05=20,B06_constant_vs_leaky=[accuracy(False),accuracy(True)])
def bench(ref):
    return batch(sample,[],not ref)[0]
sample=list(workloads())[8][1]

def extra():
    # Nym: completed callbacks do not create a new transmission
    audited=0
    for pending,gap in product(range(4),range(3)):
        issued={i:i%2 for i in range(8)}
        seen={k:v for k,v in issued.items() if k>=gap}
        for finished in range(pending+1):
            classified=[v for k,v in seen.items() if k<8-pending+finished]
            p=sum(classified);d=len(classified)-p
            lo,hi=bounds(p,d,len(seen)-len(classified),gap)
            assert lo<=sum(issued.values())/len(issued)<=hi
            audited+=1
    # data-independent diagnostic lengths eliminate the example channel
    return dict(log_windows=audited,unknown_k=bounds(2,1,1,None))
