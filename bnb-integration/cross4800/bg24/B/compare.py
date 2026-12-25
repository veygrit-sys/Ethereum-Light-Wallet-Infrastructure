from engine import workloads,batch
import time,resource,json
rows=[]
for condition,seq,seed in workloads():
    samples=[[],[]]
    for i in range(30):
        outputs={}
        for j in [i%2,1-i%2]:
            start=time.perf_counter_ns()
            outputs[j]=batch(seq,seed,bool(j))
            samples[j].append((time.perf_counter_ns()-start)/1000)
        assert outputs[0][0]==outputs[1][0]
    rows.append(dict(rate_warm_retry=condition,us_p50_p95=[[sum(sorted(s)[14:16])/2,sorted(s)[28]] for s in samples],bytes=[outputs[j][1] for j in range(2)],combined_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
print(json.dumps(rows,indent=2))
