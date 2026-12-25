from pathlib import Path
import sys,os,subprocess,json,statistics,tempfile,hashlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'reviewer'))
from run import worker,pin,check
sdk=Path(sys.argv[1]).resolve()
for f,h in [('budget.ts','3854d0e7b717812cc5fbc95970fd7aeb53d229c0'),('errors.ts','0eaf98e250f8e1f001596f7a737d1270de4fcc01')]:check(sdk/f,h)
src=worker.read_text().replace("  if (method.startsWith('sdk'))", """  if (method==='ts'||method==='wasm') {
    const v=reserveBatch(p.asset,p.limit,rows,method)
    return Buffer.from(v.buffer,v.byteOffset,v.length)
  }
  if (method.startsWith('sdk'))""").replace("function runTimed(input) {","function runTimed(input) {\n  if(method==='json')return fastJSON(input,review)").replace('outputBytes: includeIO',"""digest:createHash('sha256').update(includeIO==='io'?result:parsed).digest('hex'),
  outputBytes: includeIO""")
src="import {reserveBatch} from '"+(D/'sdk.js').as_uri()+"'\nimport {fastJSON} from '"+(D/'stream.mjs').as_uri()+"'\n"+src
src=src.replace('const ms = performance.now()',"const wire = includeIO === 'io' ? Buffer.from(result, 'utf8') : null\nconst ms = performance.now()").replace("includeIO==='io'?result:parsed","includeIO==='io'?wire:parsed")
assert 'return fastJSON' in src and 'const v=reserveBatch' in src
with tempfile.NamedTemporaryFile(mode='w',suffix='.mjs',dir=worker.parent) as f:
 f.write(src);f.flush()
 for phase,methods,count in [('core',['sdk','ts','wasm'],12),('io',['sdk-detailed','new','json'],6)]:
  if len(sys.argv)>2 and phase!=sys.argv[2]:continue
  for amount in ['unit','varied']:
   records=[]
   for j in range(count):
    for k in range(3):
     m=methods[(k+j)%3]
     r=json.loads(subprocess.check_output(['node',f.name,m,amount,'decimal','all',phase],cwd=worker.parent,env=dict(os.environ,BNB_BUDGET_SOURCE=str(sdk))))
     if r['mismatches'] or r['accepted']!=100000 or records and records[0]['digest']!=r['digest']:raise ValueError(r)
     records.append(r)
     print(json.dumps(dict(r,pair=j)),flush=True)
   for m in methods:
    a=[r for r in records if r['method']==m]
    print(phase,amount,m,round(statistics.median(r['ms'] for r in a),3),max(r['peakKiB'] for r in a),file=sys.stderr,flush=True)
