"""Audit all 1,536 observed timings and calculate both-round acceptance per condition."""
from pathlib import Path
import csv,subprocess,sys
from pins import verify
if not __debug__:raise RuntimeError('enable assertions')
verify()
def audit(folder,command):
 root=Path(folder)
 aggregate=subprocess.check_output([sys.executable,'-B',*command])
 assert aggregate==(root/'results.csv').read_bytes()
 results=list(csv.DictReader(aggregate.decode().splitlines()))
 for p in dict.fromkeys(r['profile'] for r in results):
  for k in ('fixed','varied'):
   pair=[r for r in results if [r['profile'],r['kind']]==[p,k]]
   assert [r['round'] for r in pair]==['1','2']
   a,b=pair
   both=lambda key:int(all(int(r[key]) for r in pair))
   yield ['file' if folder=='.' else folder,p,k,a['speed'],b['speed'],a['wins20'],b['wins20'],
          a['saved_pct'],b['saved_pct'],both('stable'),both('memory'),both('stable')*both('memory')]
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('trial profile kind ratio1 ratio2 win1 win2 rss_save_1 rss_save_2 stable memory both'.split())
for key,cmd in [('.',['bench.py']),('memory',['bench.py','--memory']),('accelerated',['accelerated/compare.py']),('accelerated/files',['accelerated/files/compare.py'])]:
 w.writerows(audit(key,cmd))
