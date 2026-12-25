from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reuse'))
import trial as experiment
from report import summarize
old=experiment.source
def source():
 s=old()
 assert s.count('./reuse/slab.mjs')==1
 return s.replace('./reuse/slab.mjs','./packed-native/slab.mjs')
experiment.source=source
first=experiment.order
def order():
 rows=list(first())
 if '--repeat' in sys.argv:
  for i in range(0,len(rows),2):
   a,b=rows[i:i+2]
   yield (*a[:4],b[4])
   yield (*b[:4],a[4])
 else:yield from rows
experiment.order=order
experiment.verify()
refs=experiment.references()
path=Path('packed-native')/('repeat.csv' if '--repeat' in sys.argv else 'samples.csv')
if '--run' in sys.argv:experiment.run(path,refs)
summarize(path,order(),experiment.config,refs)
