"""Validate permutation balance and each pair, then gate each implementation separately."""
from pathlib import Path
import sys,csv,itertools,subprocess,statistics
from decimal import Decimal as D
if not __debug__:raise RuntimeError('Assertions are required')
here=Path(__file__).resolve().parent
def validate(folder,script):
    actual=subprocess.check_output([sys.executable,'-B',str(folder/script)])
    assert actual==(folder/'results.csv').read_bytes()
    raw=list(csv.DictReader((folder/'observations.csv').open()))
    tab=list(csv.DictReader((folder/'results.csv').open()))
    count=2 if folder.name=="opaque" else 6 if folder.name=="overlap" else 14 if folder.name=="confirm" else 12
    assert len(raw)==96*count and len(tab)==8*count
    if folder.name=="pace":
        for a,c in zip(raw,csv.DictReader((folder/'cpu.csv').open()),strict=True):
            assert (a['case'],a['method'])==(c['case'],c['method'])
            assert all(int(c[field])>=0 for field in list(c)[2:])
    keys=list(dict.fromkeys(x['case'] for x in tab))
    methods=list(dict.fromkeys(x['method'] for x in tab))
    assert len(keys)==count and len(methods)==4 and methods[0]=='sdk'
    by={(r['case'],int(r['round']),r['method']):r for r in tab}
    median=statistics.median
    def group(key,rd,impl):
        return [r for r in raw if (r['case'],int(r['round']),r['method'])==(key,rd,impl)]
    for key in keys:
        orders=[tuple(r['method'] for r in raw if r['case']==key and int(r['round'])==n and int(r['pair'])==j)
                for n in (1,2) for j in range(1,13)]
        assert sorted(orders)==sorted(itertools.permutations(methods))
        for impl in methods[1:]:
            data=[]
            for rd in (1,2):
                sx,sy=group(key,rd,'sdk'),group(key,rd,impl)
                assert len(sx)==len(sy)==12
                x,y=([D(r['ms']) for r in v] for v in [sx,sy])
                a,b=(max(int(r['rss_KiB']) for r in v) for v in [sx,sy])
                wins=sum(p>=20*q for p,q in zip(x,y))
                ratio=median(x)/median(y)
                gate=wins>=11 and ratio>=20
                summary=by[key,rd,impl]
                assert int(summary['wins20'])==wins and bool(int(summary['stable']))==gate
                assert max(y)==D(summary['p95']) and b==int(summary['rss_KiB'])
                assert abs(D(summary['sdk_ratio'])-ratio)<=D('0.00000051')
                assert abs(D(summary['ms'])-median(y))<=D('0.00000051')
                data.append((f'{ratio:.4f}',wins,f'{100*(1-b/a):.4f}',ratio>=20,gate,b*10<=a))
            med,stable,rss=(int(all(v[j] for v in data)) for j in (3,4,5))
            yield [key,impl,*data[0][:3],*data[1][:3],med,stable,rss,stable*rss]
def main():
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('study case method ratio1 wins1 saved_pct1 ratio2 wins2 saved_pct2 median20 stable20 rss90 both'.split())
    for name,folder,script in [('A',here,'trial.py'),('B',here/'pace','trial_pace.py'),('C',here/'opaque','trial_opaque.py'),('D',here/'overlap','trial_overlap.py'),('E',here/'confirm','trial_final.py')]:
        for row in validate(folder,script):w.writerow([name,*row])
if __name__=='__main__':main()
