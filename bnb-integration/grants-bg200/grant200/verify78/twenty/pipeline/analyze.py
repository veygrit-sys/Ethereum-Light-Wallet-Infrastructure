"""Audit logs and report per-condition joint gates, deltas and repetitions."""
from pathlib import Path
import subprocess, sys, csv, json, statistics, collections, itertools, re
HERE=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('enable assertions')
core=['base','sparse','wide','mixed','combined']
amounts=['fixed','varied']
keys=[p+'-'+k for p in core for k in amounts]
def load(extra=False):
    d=HERE/'pool' if extra==2 else HERE/'target' if extra else HERE
    command='study_pool.py' if extra==2 else 'study_target.py' if extra else 'study.py'
    result=subprocess.check_output([sys.executable,'-B',str(d/command)])
    assert result==(d/'results.csv').read_bytes()
    observed=list(csv.DictReader((d/'observations.csv').open()))
    assert len(observed)==(384 if extra else 1104)
    raw=collections.defaultdict(list)
    for a in observed:raw[a['case'],int(a['round']),a['method']].append(a)
    index={}
    for r in csv.DictReader(result.decode().splitlines()):
        key=r['case'],int(r['round']),r['method']
        assert key not in index
        obs=raw[key]
        assert len(obs)==12 and [int(q['pair']) for q in obs]==list(range(1,13))
        ms=[float(q['ms']) for q in obs]
        ms_sdk=[float(q['ms']) for q in raw[key[0],key[1],'sdk']]
        med=statistics.median
        assert abs(med(ms)-float(r['ms']))<1e-6
        assert abs(med(ms_sdk)/med(ms)-float(r['sdk_ratio']))<1e-6
        assert abs(med(abs(q-med(ms)) for q in ms)-float(r['mad']))<1e-6
        assert max(ms)==float(r['p95'])
        wins=sum(x/y>=20 for x,y in zip(ms_sdk,ms))
        assert wins==int(r['wins20'])
        assert int(r['stable'])==int(med(ms_sdk)>=20*med(ms) and wins>=11)
        assert int(r['half'])==int(2*max(int(x['rss_KiB']) for x in obs)<=max(int(x['rss_KiB']) for x in raw[key[0],key[1],'sdk']))
        index[key]=r
    assert set(raw)==set(index)
    for name in dict.fromkeys(q['case'] for q in observed):
        if not extra and name.startswith('utf8-'):continue # pilot only
        runs=[tuple(q['method'] for q in observed if q['case']==name and int(q['round'])==r and int(q['pair'])==i)
              for r in (1,2) for i in range(1,13)]
        assert len(set(runs))==24 and set(runs)==set(itertools.permutations(runs[0]))
    return index
def report():
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('trial case impl speed1 speed2 wins1 wins2 min_saved_pct stable half passed'.split())
    for extra in (0,1,2):
        data=load(extra)
        for name in dict.fromkeys(k[0] for k in data):
            for mode in (['queued','pool'] if extra==2 else ['review','queued'] if extra else ['review']):
                a,b=[data[name,r,mode] for r in (1,2)]
                stable=int(a['stable']==b['stable']=='1')
                half=int(a['half']==b['half']=='1')
                label='transfer' if extra==2 else 'repeat' if extra else 'pilot' if name.startswith('utf8-') else 'primary'
                out.writerow([label,name,mode,a['sdk_ratio'],b['sdk_ratio'],a['wins20'],b['wins20'],
                              min(float(q['saved_pct']) for q in (a,b)),stable,half,stable*half])
def verified():
    for name,number in [('axioms',22),('hybrid-axioms',10),('digit-axioms',7)]:
        lines=(HERE/'formal'/(name+'.txt')).read_text().splitlines()
        assert len(lines)==number
        for q in lines:
            m=re.fullmatch(r"'[\w.]+' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])",q)
            assert m and (not m[1] or set(m[1].split(', '))<={'propext','Quot.sound','Classical.choice'})
    def read(f):return json.loads((HERE/f).read_text())
    tr=read('formal/cross.json')
    assert tr['queries']==1494 and tr['mismatches']==0
    ids=read('id/tests.json')
    assert ids['canonical']==70157 and sum(n for k,n in ids.items() if k.endswith('_probes'))==445170
    q=read('integration.json')
    assert q['mismatches']==0 and q['lateRejections']==12 and q['rows']==200511
    rust=read('rust/cpp-smoke.json')
    assert rust['rust_measured'] is False and rust['runs']==24
    for c in rust['cases'].values():
        raw=c['ns']['cpp']
        assert len(raw['samples'])==24 and statistics.median(raw['samples'])==raw['median']
    return rust
if __name__=='__main__':
    verified()
    report()
