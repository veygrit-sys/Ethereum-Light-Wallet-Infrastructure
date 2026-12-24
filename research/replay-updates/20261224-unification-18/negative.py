from pathlib import Path
import tempfile,sys,shutil,subprocess
d=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError
with tempfile.TemporaryDirectory() as w:
 p=Path(w)/'receipt'
 shutil.copytree(d,p)
 for file,kind in [('coverage-merged.tsv','duplicate'),('coverage-merged.tsv','drop'),('receipt.json','blob')]:
  t=p/file;s=t.read_text()
  if kind=='blob':
   import json
   obj=json.loads(s)
   obj['upstream'][0]['files'][0]['blob']='0'*40
   t.write_text(json.dumps(obj))
  else:
   rows=s.splitlines()
   if kind=='duplicate':rows[-1]=rows[1]
   else:rows.pop()
   t.write_text('\n'.join(rows)+'\n')
  proc=subprocess.run([sys.executable,'-B',str(p/'check.py'),*sys.argv[1:]],capture_output=True,text=True)
  assert proc.returncode and 'AssertionError' in proc.stderr,proc.stderr
  print('rejected',kind)
  t.write_text(s)
