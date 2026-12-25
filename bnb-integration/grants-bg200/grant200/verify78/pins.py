import sys,os,hashlib,json
from pathlib import Path
if not __debug__ or os.getenv('PYTHONOPTIMIZE'):raise SystemExit('enable all checks')
for name,expected in json.load(open('pins.json')).items():
 path=Path('..')/name
 if not path.exists() and name.startswith('audit80/'):path=Path('../round3')/path.name
 b=path.read_bytes()
 if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=expected:raise SystemExit('unexpected input '+name)
print('pins OK')
