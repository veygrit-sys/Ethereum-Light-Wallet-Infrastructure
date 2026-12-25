from pathlib import Path
import json,hashlib
def verify():
 root=Path(__file__).resolve().parent
 for f,h in json.loads((root/'pins.json').read_text()).items():
  b=(root.parent/f).read_bytes()
  if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=h:raise RuntimeError('unexpected dependency '+f)
if __name__=='__main__':verify()
