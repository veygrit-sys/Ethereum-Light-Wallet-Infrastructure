"""Compare queue geometry with the same pool writer and file-to-file boundary."""
import hashlib
from itertools import permutations
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

CASES = ['combined-varied', 'utf8-varied']
METHODS = ('sdk', 'baseline', 'short', 'long')
GEOMETRY = {'baseline': (2048, 8), 'short': (1024, 4), 'long': (4096, 4)}


def replace(path, old, new):
    text = path.read_text()
    assert text.count(old) == 1, (path, old)
    path.write_text(text.replace(old, new))


def build(work, name, rows, depth, profile=False):
    base = work / name
    for part in ('native', 'accelerated', 'pipeline'):
        shutil.copytree(part, base / part, ignore=shutil.ignore_patterns('studies', '*.csv', '*.jsonl'))
    out = base / 'pipeline/output.h'
    replace(out, 'rows=2048,depth=8', f'rows={rows},depth={depth}')
    driver = base / 'driver.cpp'
    driver.write_text((base / 'native/review.cpp').read_text().replace(
        '#include "review.h"', '#include "pipeline/target/buffer.h"').replace(
        'budget::run(', 'bounded::file('))
    if profile:
        header = base / 'pipeline/profile.h'
        header.write_text("""
#pragma once
#include <chrono>
namespace local_profile {
using Clock = std::chrono::steady_clock;
// Each counter belongs to one stage. Read only after both workers join.
inline double produce_wait=0, format_wait=0, sink=0, utf8=0, lookup=0;
struct Measure {
 double& result;
 Clock::time_point start=Clock::now();
 ~Measure(){result+=std::chrono::duration<double,std::milli>(Clock::now()-start).count();}
};
}
""")
        replace(out, '#include "scan.h"', '#include "profile.h"\n#include "scan.h"')
        for path, cond, field in [
            (out, 'space.wait(g,[&]{return failed||produced-consumed<depth;});', 'produce_wait'),
            (base/'pipeline/target/buffer.h','free.wait(g,[&](){return end-start<pages||error;});','format_wait'),
        ]:
            replace(path, cond, '{local_profile::Measure t{local_profile::'+field+'}; '+cond+'}')
        replace(base/'pipeline/target/buffer.h','bool ok=sink(v);',
                'bool ok;{local_profile::Measure t{local_profile::sink};ok=sink(v);}')
        scan = base/'pipeline/scan.h'
        replace(scan,'if(!exactid::readId(r.src,id,validId)||!r.take(R"(,"units":")"))return false;',
                '{local_profile::Measure t{local_profile::utf8};'
                'if(!exactid::readId(r.src,id,validId)||!r.take(R"(,"units":")"))return false;}')
        replace(scan,'known=general->contains(id);','{local_profile::Measure t{local_profile::lookup};known=general->contains(id);}')
        replace(driver, 'return 0;\n}', '''std::fprintf(stderr,"%.6f,%.6f,%.6f,%.6f,%.6f\\n",
 local_profile::produce_wait,local_profile::format_wait,local_profile::sink,local_profile::utf8,local_profile::lookup);
 return 0;
}''')
    outpath = base / 'review'
    subprocess.run(['g++','-DBUDGET_TRANSFER','-std=c++17','-O3','-Wall','-Wextra',
                    '-Werror','-pthread',str(driver),'-o',str(outpath)],check=True)
    return outpath


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def run_one(cmd, src, dst, expected):
    a = subprocess.run([*cmd,src,dst],check=True,capture_output=True,text=True,timeout=40)
    ms,rss = a.stdout.strip().split(',')
    assert dst.stat().st_size == expected['bytesOut']
    assert digest(dst) == expected['responseSHA']
    dst.unlink()
    return dict(ms=float(ms),rss_KiB=int(rss),sha256=expected['responseSHA']),a.stderr.strip()


def main(frames, output):
    all_inputs = json.loads(Path('manifest.json').read_text()) | json.loads(Path('pipeline/extra.json').read_text())
    for case in CASES:
        assert digest(frames/case) == all_inputs[case]['inputSHA']
    with tempfile.TemporaryDirectory() as bd, tempfile.TemporaryDirectory(dir=frames) as wd:
        dst = Path(wd)/'out'
        methods = {'sdk': ['node','adapter.mjs']}
        for m,(rows,depth) in GEOMETRY.items():
            methods[m] = [build(Path(bd),m,rows,depth)]
        profiler = build(Path(bd),'profile',*GEOMETRY['baseline'],profile=True)
        with (output/'paired.jsonl').open('x') as raw:
            # Two rounds of 12, each method first in three pairs per round.
            bases = list(permutations(METHODS[1:]))
            for t in range(24):
                for case in CASES[t%2:]+CASES[:t%2]:
                    order = ['sdk', *bases[t//4]]
                    order = order[t%4:]+order[:t%4]
                    for j,m in enumerate(order,1):
                        r,_=run_one(methods[m],frames/case,dst,all_inputs[case])
                        raw.write(json.dumps(dict(case=case,round=1+t//12,pair=1+t%12,
                                                  position=j,method=m,**r))+'\n')
                        raw.flush()
        with (output/'profile.jsonl').open('x') as raw:
            for i in range(5):
                for case in CASES:
                    r,err=run_one([profiler],frames/case,dst,all_inputs[case])
                    times=dict(zip(('producer_wait','formatter_wait','sink','utf8','lookup'),
                                   map(float,err.split(',')),strict=True))
                    raw.write(json.dumps(dict(case=case,rep=i+1,**r,**times))+'\n')
    for case in CASES:
        assert digest(frames/case)==all_inputs[case]['inputSHA']


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('assertions required')
    main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
