"""Create a single offline reviewer page from the checked workspace."""
from run import D,pin,compact,review,cache
import json,csv
data=json.loads((D/'sdk.json').read_text())
assert data['source']==pin and len(data['raw'])==88
assert all(x['accepted']==x['rows']==100000 and x['mismatches']==0 for x in data['raw'])
samples=list(csv.DictReader(cache.open()))
assert len(samples)==640
cases={k:[[int(x['raw_B']),int(x['padded_B'])] for x in samples if x['design']=='held_out' and x['target']==k] for k in 'AB'}
assert all(len(z)==64 for z in cases.values())
assert [sum(2*x[i]<191843 for x in cases['A']) for i in (0,1)]==[52,2]
def body(p):
 return '\n'.join(l.removeprefix('export ') for l in p.read_text().splitlines() if not l.startswith('import '))
code='const candidate=(()=>{\nconst optimized=()=>{throw Error("Outside browser range")}\n'+body(compact)+'\nconst fallback=detailed\n'+body(review)+'\nreturn review})()\n'
report={'cases':cases,'sdk':data,'tests':json.loads((D/'correctness.json').read_text())}
script=code+(D/'reference.js').read_text()+'\nconst report='+json.dumps(report,separators=(',',':'))+'\n'+(D/'app.js').read_text()
assert '</script' not in script.lower()
(D/'index.html').write_text((D/'page.html').read_text().replace('/*BUNDLE*/',script))
