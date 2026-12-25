"""Second study. Balance all 24 orders and record process accounting separately."""
from pathlib import Path
import sys,os,resource,csv
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from trial import study
study.here=here
study.methods=lambda k:['sdk','steady','two','pace']
if __name__=='__main__':
    if len(sys.argv)>1:
        if len(sys.argv)!=3 or sys.argv[1]!='--run':raise SystemExit('--run FRAMES')
        actual=study.subprocess.check_output
        def usage():
            r=resource.getrusage(resource.RUSAGE_CHILDREN)
            return r.ru_utime,r.ru_stime,r.ru_minflt,r.ru_nvcsw,r.ru_nivcsw
        with (here/'cpu.csv').open('x') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['case','method','user_us','kernel_us','minor','voluntary','involuntary'])
            def call(args,**kwargs):
                a=usage()
                v=actual(args,**kwargs)
                delta=[round((x-y)*(1e6 if j<2 else 1)) for j,(x,y) in enumerate(zip(usage(),a))]
                w.writerow([Path(args[-2]).name,'sdk' if args[0]=='node' else Path(args[0]).name,*delta])
                f.flush()
                return v
            study.subprocess.check_output=call
            study.run(Path(sys.argv[2]).resolve(),Path(os.environ['BUDGET_BUILD']).resolve())
    study.summary()
