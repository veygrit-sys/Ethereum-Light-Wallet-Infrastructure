"""No-network probe and offline-only SDK provision in a caller-selected work directory."""
import json,os,pathlib,shutil,subprocess,sys
work=pathlib.Path(sys.argv[1]).resolve();work.mkdir(parents=True,exist_ok=True)
def cmd(a,**kw):
 try:
  p=subprocess.run(a,capture_output=True,text=True,timeout=45,**kw)
  return {'returncode':p.returncode,'stdout':p.stdout.strip()[:2500],'stderr':p.stderr.strip()[:2500]}
 except (OSError,subprocess.TimeoutExpired) as e:return {'error':str(e)}
def tool(n,env=None):
 p=os.environ.get(env or n.upper()) or shutil.which(n)
 return {'path':p,'version':cmd([p,'--version']) if p and pathlib.Path(p).resolve().name not in ('rustup','elan') else None}
sdk=work/'sdk';sdk.mkdir(exist_ok=True)
if not (sdk/'package.json').exists():(sdk/'package.json').write_text('{"name":"offline-cronos-grant-lab","version":"0.0.0","private":true}\n')
# Offline npm only; scripts, telemetry/audit/funding commands disabled. No substitute package.
sdk_install=cmd(['npm','install','--offline','--ignore-scripts','--no-audit','--no-fund','--save-exact','@crypto.com/facilitator-client@1.0.4'],cwd=sdk)
sdk_probe=cmd(['node','--input-type=module','-e',"const m=await import('@crypto.com/facilitator-client'); if(typeof m.Facilitator!=='function')process.exit(2); console.log('official module loaded; no endpoint called')"],cwd=sdk)
sealed=os.environ.get('VEYG_RESEARCH_ENV','/workspace/scratch/e3293ad7d8ec/research-env')
print(json.dumps({'tools':{n:tool(n,e) for n,e in [('g++','CXX'),('rustc','RUSTC'),('cargo','CARGO'),('lean','LEAN'),('lake','LAKE'),('node','NODE'),('npm','NPM'),('python3','PYTHON')]},'wasm_runtime':cmd(['node','-e','console.log(typeof WebAssembly.Instance)']),'sealed_lean_env':{'path':sealed,'present':pathlib.Path(sealed).is_dir()},'official_sdk':{'name':'@crypto.com/facilitator-client','version':'1.0.4','install':sdk_install,'import':sdk_probe},'network':'offline only'},indent=2))
