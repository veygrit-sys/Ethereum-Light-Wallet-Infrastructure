"""Build additive experimental variants from the exact earlier reviewer."""
from pathlib import Path
from hashlib import sha1
import argparse, os, subprocess, tempfile
HERE=Path(__file__).resolve().parent
SRC=HERE.parent
OLD=SRC.parent
def read(f,sha):
 b=f.read_bytes()
 if sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=sha:raise ValueError(f)
 return b.decode()
def change(s,a,b,n=1):
 if s.count(a)!=n:raise ValueError((a,s.count(a)))
 return s.replace(a,b)
def generate(path,mode):
 s=read(SRC/'scan.h','18d2e42e62a76233fcd80d8e490da614a6eae2a0')
 s=change(s,'#include "id/index.h"','#include "routing.h"\n#include "windows.h"')
 if mode!='buckets':s=s.replace('exactid::Index','steady::MixedIndex')
 s=change(s,'template<bool big,class Out>', 'template<bool big,class Out,class Spans>')
 s=change(s,'std::vector<Segment>& spans){','Spans& spans,steady::Window *pages=nullptr){')
 s=change(s,'   if(adjoining)spans.back().end=r.src.data();\n   else spans.push_back({start,r.src.data()});','   steady::record(spans,adjoining,start,r.src.data());')
 s=change(s,'  adjoining=code>=0;', '''  adjoining=code>=0;
  if(pages)pages->advance(r.src.data());''')
 (path/'scan.h').write_text(s)
 s=read(SRC/'output.h','4f45ee9544f99a73f2d1ca888eca1746ddf17c37')
 s=change(s,'const std::vector<Segment>&','const steady::Runs&',2)
 s=change(s,'std::vector<Segment> spans;','steady::Window pages;\n steady::Runs spans(input.data(),&pages);\n if(mapped)pages.set(input);')
 s=change(s,'(r,p,q,spans)','(r,p,q,spans,&pages)',2)
 s=change(s,'int file(V input,Sink sink){','int file(V input,Sink sink,bool mapped=false){')

 s=change(s,'constexpr size_t rows=2048,depth=8;', 'constexpr size_t rows=2048,depth=6;')
 s=s.replace('393216','196608')
 (path/'output.h').write_text(s)
 s=read(SRC/'target/buffer.h','e6ab2335eaac018c854a3e7cafb6cbcd4843b3a2')
 s=change(s,'#include "../output.h"','#include "output.h"')
 s=change(s,'template<class Sink> int file(V input,Sink s){','template<class Sink> int file(V input,Sink s,bool mapped=false){')
 s=change(s,'typename Files<Sink>::Producer{output});','typename Files<Sink>::Producer{output},mapped);')
 s=s.replace('393216','196608')
 (path/'buffer.h').write_text(s)
 s=read(OLD/'native/review.cpp','65f953cdb18dc7ca8be2c1ddb495a9b3084773c0')
 s=change(s,'#include "review.h"','#include "buffer.h"')
 s=change(s,'budget::run(',('bounded::file(' if mode!='two' else 'batch::file('))
 # Borrowed contiguous spans can be copied from the already open input.
 s=change(s,' close(fd);',' int source=fd;')
 s=change(s,'return save.writeAll(b);','return steady::writeSpan(source,static_cast<const char*>(data),n,b,save);')
 s=change(s,' munmap(data,n);',' close(source);\n munmap(data,n);')
 s=change(s,'return steady::writeSpan(source,static_cast<const char*>(data),n,b,save);});' ,'return steady::writeSpan(source,static_cast<const char*>(data),n,b,save);},true);')
 (path/'review.cpp').write_text(s)
def build(dest,mode):
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp)
  generate(path,mode)
  args=['g++','-std=c++17','-pthread','-O3','-Wall','-Wextra','-Werror','-I'+str(HERE),'-I'+str(SRC)]
  if mode!='two': args+=['-DBUDGET_TRANSFER']
  subprocess.run([*args,str(path/'review.cpp'),'-o',str(dest/mode)],check=True)
if __name__=='__main__':
 args=argparse.ArgumentParser()
 args.add_argument('directory',type=Path)
 args.add_argument('variants',nargs='*')
 opts=args.parse_args()
 opts.directory.mkdir(exist_ok=True,parents=True)
 for mode in opts.variants or ['two','buckets','steady']:
  if mode not in ['two','buckets','steady']:raise ValueError(mode)
  build(opts.directory.resolve(),mode)
