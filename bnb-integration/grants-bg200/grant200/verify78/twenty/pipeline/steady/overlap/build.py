"""Overlap wide parsing with ordered decisions. The small-number path is unchanged."""
from pathlib import Path
import importlib.util,sys,tempfile,subprocess
here=Path(__file__).resolve().parent
d=here.parent
spec=importlib.util.spec_from_file_location('origin',d/'build.py')
origin=importlib.util.module_from_spec(spec)
spec.loader.exec_module(origin)
def generate(path,variant):
 origin.generate(path,'buckets' if variant=='ahead_exact' else 'steady')
 f=path/'scan.h'
 s='#include <thread>\n#include <condition_variable>\n#include <mutex>\n'+f.read_text()
 typename='exactid::Index' if variant=='ahead_exact' else 'steady::MixedIndex'
 s=origin.change(s,'template<bool big,class Out,class Spans>',f'''using GeneralIndex={typename};
#include "ahead.h"
template<bool big,class Out,class Spans>''')
 s=origin.change(s,' if(r.src=="]}")return 0;', ''' if constexpr(big){
  if(r.src.size()>=(1u<<20))return overlap(r,p,out,spans,pages);
 }
 if(r.src=="]}")return 0;''')
 f.write_text(s)
def compile_to(dest,variant):
 assert variant in ('ahead','ahead_exact')
 dest.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp);generate(path,variant)
  subprocess.run(['g++','-std=c++17','-O3','-pthread','-DBUDGET_TRANSFER','-Wall','-Wextra','-Werror',
   '-I'+str(here),'-I'+str(d),'-I'+str(d.parent),str(path/'review.cpp'),'-o',str(dest/variant)],check=True)
if __name__=='__main__':
 for v in ['ahead','ahead_exact']:compile_to(Path(sys.argv[1]),v)
