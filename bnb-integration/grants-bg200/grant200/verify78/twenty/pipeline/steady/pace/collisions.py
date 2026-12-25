"""Falsify prefix-only header or amount reuse. The first eight bytes coincide."""
from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import fixtures
work=Path(sys.argv[1])
p,rows=fixtures.fixture('wide','varied',21000)
p.update(limit=str((1<<256)-1),single='123456789876543210123456789',recipients=['x','xy','xx'])
amounts=['12345678','123456789','123456789x','12345678000','123456789876543210123456789',
         '123456789876543210123456790','12345678'+'9'*71,'12345678'+'9'*70,'0','001','2','']
for j,r in enumerate(rows):
    r.update(recipient=['x','xy','x','xx','xz','x','x9'][j%7],units=amounts[j%len(amounts)])
    if j%17==3:r['chain']=204
    if j%10==3:r['id']=rows[j-1]['id']
source=fixtures.pack(dict(p=p,rows=rows))
req,out=work/'collision',work/'checked'
req.write_bytes(source)
expected,counts=fixtures.oracle(p,rows)
assert len(source)>1<<20 and len(counts)==5,counts
for name in ['steady','pace','ahead','ahead_exact']:
    subprocess.run([work/name,req,out],stdout=subprocess.DEVNULL,check=True)
    assert out.read_bytes()==fixtures.pack(expected)
    req.write_bytes(source[:-3]+b'x"}]}')
    assert subprocess.run([work/name,req,out]).returncode==3
    assert out.read_bytes()==fixtures.pack(expected)
    req.write_bytes(source)
print('Same slot, different spelling:',len(rows),dict(counts))
