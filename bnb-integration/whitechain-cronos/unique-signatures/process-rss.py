"""Sample concurrent process-tree RSS (10 ms); no system memory or exact peak claim."""
import subprocess,pathlib,sys,time,json
here=pathlib.Path(__file__).resolve().parents[1]/'sdk-stream';fixtures=sys.argv[1]
def rss(pid):
 try:
  p=pathlib.Path('/proc')/str(pid);v=int(next(s for s in (p/'status').read_text().splitlines() if s.startswith('VmRSS:')).split()[1])
  children=[]
  try:children=(p/'task'/str(pid)/'children').read_text().split()
  except OSError:
   for q in pathlib.Path('/proc').iterdir():
    if q.name.isdigit():
     try:
      parent=next(z for z in (q/'status').read_text().splitlines() if z.startswith('PPid:')).split()[1]
      if parent==str(pid):children.append(q.name)
     except (OSError,StopIteration):pass
  return v+sum(rss(int(c)) for c in children)
 except (OSError,StopIteration,ValueError):return 0
for profile in ('ordinary','wide'):
 for mode in ('previous','cached'):
  p=subprocess.Popen(['node',str(here/'integrated-bench.mjs'),fixtures,profile,mode,'8192'],stdout=subprocess.PIPE,text=True);peak=0;ns=0
  while p.poll() is None:
   peak=max(peak,rss(p.pid));ns+=1;time.sleep(.010)
  out=json.loads(p.stdout.read());assert p.returncode==0
  out.update(sampled_tree_peak_rss_kib=peak or None,samples=ns,measure='sampled sum Node+descendant RSS, shared pages may double count; no exact peak guarantee')
  print(json.dumps(out),flush=True)
