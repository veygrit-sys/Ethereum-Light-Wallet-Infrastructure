import json,resource,platform,time,sys
import engine
if not __debug__:raise RuntimeError('assertions required')
result=engine.verify()
result.update(engine.extra())
assert engine.bench(True)==engine.bench(False)
def measure(ref):
    t=time.perf_counter_ns()
    engine.bench(ref)
    return (time.perf_counter_ns()-t)/1000
samples=[[],[]]
for i in range(30):
    for j in [i%2,1-i%2]:samples[j].append(measure(j==0))
print(json.dumps(dict(python=sys.version.split()[0],arch=platform.machine(),tests=result,
    ref_then_candidate_us_p50_p95=[[sum(sorted(s)[14:16])/2,sorted(s)[28]] for s in samples],
    process_peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,samples_us=samples),indent=2))
