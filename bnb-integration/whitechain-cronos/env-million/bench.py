"""Fresh processes, full file input/output and startup, child RSS via wait4."""
import hashlib,json,os,pathlib,statistics,sys,time,subprocess
here=pathlib.Path(__file__).resolve().parent
work=pathlib.Path(sys.argv[1]).resolve()
receipts=[json.loads(s) for s in (work/'data-receipt.jsonl').read_text().splitlines()]
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(cmd):
 start=time.perf_counter_ns()
 p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 _,status,usage=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status)
 err=p.stderr.read();p.stderr.close();out=p.stdout.read();p.stdout.close()
 if p.returncode:raise RuntimeError((cmd,p.returncode,err.decode(errors='replace')))
 return (time.perf_counter_ns()-start)/1e6,usage.ru_maxrss,int(out.strip()) if out.strip().isdigit() else None
for r in receipts:
 mode=r['mode'];src=work/(mode+'.bin')
 if digest(src)!=r['data_sha256']:raise ValueError('data hash')
 engines=['cpp','bigint'] if mode=='wide' else ['cpp','ts','wasm']
 if (work/'kernel-rust').is_file():engines.append('rust')
 samples={e:[] for e in engines};rss={e:[] for e in engines};hwm={e:[] for e in engines}
 # Rotate ordering, no persistent process or kernel warmup advantage.
 for t in range(7):
  for e in engines[t%len(engines):]+engines[:t%len(engines)]:
   out=work/'output.bin';out.unlink(missing_ok=True)
   b=[str(work/('kernel-'+e)),mode] if e in ('cpp','rust') else ['node',str(here/'kernel.mjs'),mode,e]
   dt,mem,peak=run(b+[r['budget_hex'],str(src),str(out)])
   if out.stat().st_size!=r['rows'] or digest(out)!=r['expected_flags_sha256']:raise ValueError('output mismatch '+e)
   samples[e].append(dt);rss[e].append(mem);hwm[e].append(peak)
 for e in engines:
  print(json.dumps({'mode':mode,'engine':e,'rows':r['rows'],'samples_ms':samples[e],'median_ms':statistics.median(samples[e]),'rss_samples_kib':rss[e],'max_rss_kib':max(rss[e]),'proc_vmhwm_samples_kib':hwm[e],'max_proc_vmhwm_kib':max(hwm[e]) if all(v is not None for v in hwm[e]) else None,'output_sha256':r['expected_flags_sha256'],'scope':'fresh process startup + binary file input/output + arithmetic kernel; not full SDK'}))
