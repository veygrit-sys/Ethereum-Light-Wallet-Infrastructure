"""Paired file I/O trial and separate stage timing. Run from the twenty folder."""
import csv
import hashlib
import json
from pathlib import Path
from statistics import median
import subprocess
import tempfile
import sys

MANIFEST = json.loads(Path('manifest.json').read_text())
CASES = ['base-fixed', 'base-varied', 'combined-fixed', 'combined-varied']
METHODS = ('sdk', 'chunk128', 'chunk512')

def pin(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()

def build(tmp, chunk, profiled=False):
    src = tmp / ('profile' if profiled else str(chunk))
    native = src / 'native'
    accelerated = src / 'accelerated'
    native.mkdir(parents=True)
    accelerated.mkdir()
    header = Path('native/review.h').read_text()
    assert header.count('char chunk[131072]') == 1
    (native / 'review.h').write_text(header.replace('char chunk[131072]', f'char chunk[{chunk}]'))
    (native / 'wide.h').write_bytes(Path('native/wide.h').read_bytes())
    (accelerated / 'fast.h').write_bytes(Path('accelerated/fast.h').read_bytes())
    driver = Path('native/review.cpp').read_text()
    assert driver.count('return save.finish(dst)?0:2;') == 1
    driver = driver.replace('#include "review.h"', '#include "fast.h"').replace('budget::run(', 'faster::run(')
    if profiled:
        driver = driver.replace(' int code=faster::run(', ''' using Clock=std::chrono::steady_clock;
 double sink_ms=0;
 size_t sink_calls=0, sink_bytes=0;
 auto review_start=Clock::now();
 int code=faster::run(''')
        driver = driver.replace('[&](std::string_view b){return save.writeAll(b);}', '''[&](std::string_view b){
    auto start=Clock::now();
    bool ok=save.writeAll(b);
    sink_ms+=std::chrono::duration<double,std::milli>(Clock::now()-start).count();
    ++sink_calls;
    sink_bytes+=b.size();
    return ok;
   }''')
        driver = driver.replace(' munmap(data,n);', ''' double review_ms=std::chrono::duration<double,std::milli>(Clock::now()-review_start).count();
 munmap(data,n);''')
        driver = driver.replace(' return save.finish(dst)?0:2;', ''' auto publish_start=Clock::now();
 if(!save.finish(dst))return 2;
 double publish_ms=std::chrono::duration<double,std::milli>(Clock::now()-publish_start).count();
 std::fprintf(stderr,"%.6f,%.6f,%.6f,%zu,%zu\\n",review_ms,sink_ms,publish_ms,sink_calls,sink_bytes);
 return 0;''')
    cpp = accelerated / 'driver.cpp'
    cpp.write_text(driver)
    target = src / 'review'
    subprocess.run(['g++', '-std=c++17', '-O3', '-Wall', '-Wextra', '-Werror', str(cpp), '-o', str(target)], check=True)
    return target

def sample(command, name, frames, dst, detail=False):
    r = subprocess.run([*command, str(frames / name), str(dst)], check=True, capture_output=True, text=True)
    ms, rss = r.stdout.strip().split(',')
    expected = MANIFEST[name]
    assert dst.stat().st_size == expected['bytesOut']
    assert pin(dst) == expected['responseSHA']
    dst.unlink()
    result = {'ms': float(ms), 'rss_KiB': int(rss), 'responseSHA': expected['responseSHA']}
    if detail:
        a,b,c,n,sz = r.stderr.strip().split(',')
        assert int(sz) == expected['bytesOut']
        result.update(review_ms=float(a), sink_ms=float(b), publish_ms=float(c), sink_calls=int(n))
    return result

def main(frames, out):
    assert out.is_dir()
    for name in CASES:
        assert pin(frames / name) == MANIFEST[name]['inputSHA']
    with tempfile.TemporaryDirectory() as bd, tempfile.TemporaryDirectory(dir=frames) as td, (out/'paired.jsonl').open('x') as rows:
        path = Path(td)
        commands = {'sdk': ['node', 'adapter.mjs']}
        for k in (128, 512):
            commands[f'chunk{k}'] = [str(build(Path(bd), k*1024))]
        profile = build(Path(bd), 128*1024, True)
        for round_num in (1, 2):
            for i in range(12):
                for j in range(len(CASES)):
                    case = CASES[(i+j+round_num) % len(CASES)]
                    for at in range(3):
                        method = METHODS[(at+i+j+round_num) % len(METHODS)]
                        result = sample(commands[method], case, frames, path/'result')
                        rows.write(json.dumps(dict(round=round_num, case=case, pair=i+1, position=at+1, method=method, **result))+'\n')
                        rows.flush()
        with (out/'profile.jsonl').open('x') as details:
            for i in range(5):
                for name in CASES:
                    result = sample([str(profile)], name, frames, path/'result', True)
                    details.write(json.dumps(dict(case=name, rep=i+1, **result))+'\n')

if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('assertions required')
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
