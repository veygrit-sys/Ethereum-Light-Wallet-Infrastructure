"""Offline all-accepted target. Recompute reports separately with report.py."""
import base64,json,subprocess,csv,hashlib
from pathlib import Path
import setup
assert __debug__
names=['upstream','optimized','detailed','compact']
schedules=['0132','1203','2310','3021']
# Each method occupies each position once per four repetitions.
data=[('unit','decimal'),('varied','decimal'),('unit','opaque'),('varied','opaque')]
with open('measurements.csv','x') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['amount','ids','rep','order','method','ms','peakKiB','errors'])
 for rep in range(12):
  for i in ((rep+j)%4 for j in range(4)):
   a,ids=data[i]
   if ids=='opaque' and rep>=4:continue
   for j,k in enumerate(schedules[(rep+i)%4]):
    m=names[int(k)]
    r=json.loads(subprocess.check_output(['node','worker.mjs',m,'100000',a,'all',ids]))
    assert r['method']==m and r['n']==100000
    v=base64.b64decode(r['vector'],validate=True)
    assert v==b'\1'*100000
    w.writerow([a,ids,rep,j,m,r['ms'],r['peakKiB'],0]);f.flush()
