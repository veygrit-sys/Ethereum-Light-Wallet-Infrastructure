"""Full JSON instantiation + I/O + fresh process; separate tasks preserve scope."""
import hashlib,json,pathlib,statistics,subprocess,sys,time
here=pathlib.Path(__file__).resolve().parent;work=pathlib.Path(sys.argv[1]).resolve()
for profile in ('ordinary','wide'):
 signed=work/(profile+'.json');x=json.loads(signed.read_text());p=x['policy'];scale=1 if profile=='ordinary' else 1<<80
 # Synthetic budget rows: distinct/duplicate IDs, mixed rejections and two integer widths.
 n=50000;rows=[]
 for i in range(n):
  j=i%40000;rows.append(dict(id='row-'+str((j*7919)%40009),chain=338 if j%11==0 else 25,asset=p['asset'],agent=p['agent'],recipient=p['recipients'][0],revision=p['revision'],units=str((j%97+1)*scale)))
 pp={**p,'limit':str(900000*scale),'single':str(100*scale)}
 pre=work/(profile+'-preflight.json');pre.write_text(json.dumps(dict(policy=pp,rows=rows,now=100),separators=(',',':')))
 rows2=[]
 for i in range(12000):
  j=i%9000;rows2.append(dict(chain=25,asset=p['asset'],agent=p['agent'],recipient=p['recipients'][0],revision=p['revision'],units=str((j%97+1)*scale),nonce='0x'+format(j,'064x')))
 led=work/(profile+'-ledger.json');led.write_text(json.dumps(dict(policy={**pp,'limit':str(220000*scale)},rows=rows2,now=100),separators=(',',':')))
 for task,src,count in [('preflight',pre,n),('ledger',led,len(rows2)),('signature',signed,len(x['envelopes'])),('integrated',signed,len(x['envelopes']))]:
  samples={key:[] for key in ['reference','native']};metrics={key:[] for key in samples};hashes={}
  for trial in range(5):
   for mode in (('reference','native') if trial%2==0 else ('native','reference')):
    dst=work/'bench-out.json';t=time.perf_counter_ns()
    r=subprocess.run(['node',str(here/'bench-worker.mjs'),task,mode,str(src),str(dst),str(work/'kernel-cpp')],capture_output=True,text=True,check=True)
    elapsed=(time.perf_counter_ns()-t)/1e6
    h=hashlib.sha256(dst.read_bytes()).hexdigest()
    if mode in hashes:assert hashes[mode]==h
    hashes[mode]=h;samples[mode].append(elapsed);metrics[mode].append(json.loads(r.stdout))
  assert hashes['reference']==hashes['native'],(task,profile,hashes)
  print(json.dumps({'profile':profile,'task':task,'rows':count,'input_bytes':src.stat().st_size,'output_sha256':hashes['native'],'reference_ms':samples['reference'],'native_ms':samples['native'],'reference_median_ms':statistics.median(samples['reference']),'native_median_ms':statistics.median(samples['native']),'ratio':statistics.median(samples['reference'])/statistics.median(samples['native']),'reference_memory':metrics['reference'],'native_memory':metrics['native'],'scope':'fresh process JSON file I/O; local only; speed ratio median, no full chain or facilitator'}),flush=True)
