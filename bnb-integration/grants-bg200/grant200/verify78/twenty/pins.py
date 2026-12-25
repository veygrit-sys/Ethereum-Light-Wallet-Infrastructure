from pathlib import Path
from hashlib import sha1
def verify():
 root=Path(__file__).resolve().parent
 for f,h in {
 '../tenfold/sdk.mjs':'55a42869bf8b619987ef4fd3de33de99cdde7fd2',
 '../tenfold/worker.mjs':'5d8e3d0a7859889548b3f6080896f080d08b7ecd',
 '../allfit/compact.mjs':'0368bcc236c68116c7dd43ff01785b6fad0cc6a4',
 '../performance/optimized.mjs':'23e8da3c7af8a40729b3f2c0b04cf9c76cae9a57',
 '../../round1/core.mjs':'b74fda5bea8e5feae76ed6cd8cb35da81f567c0f',
 '../../modules.mjs':'68e79faed2f35eee28ed1fb310569eb981f3d933'}.items():
  b=(root/f).read_bytes()
  if sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=h:raise RuntimeError(f)
if __name__=='__main__':verify()
