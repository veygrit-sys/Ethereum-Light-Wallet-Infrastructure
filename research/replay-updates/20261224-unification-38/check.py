"""Verify fixed input blobs, per-ID joins, and the counts of actual verification runs."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys

ROOT=Path(__file__).resolve().parent


def blob(p):
    data=p.read_bytes()
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()


def rows(p):
    with p.open() as f:
        return list(csv.DictReader(f,delimiter='\t'))


def main():
    p=argparse.ArgumentParser()
    for field in ['common','specialist','originals','previous','progress']:
        p.add_argument(field,type=Path)
    a=p.parse_args()
    r=json.loads((ROOT/'receipt.json').read_text())
    assert len(r['baseline']['sources'])==3
    assert blob(a.progress)==r['original_progress']['blob']
    for key,value in r['prior_coverage'].items():
        assert blob(a.previous/f'{key}.tsv')==value
    total=0
    for folder,pins in zip((a.common,a.specialist),r['upstream']):
        for x in pins['files']:
            assert blob(folder/Path(x['path']).name)==x['blob'],x['path']
            total+=1
    for x in r['original_specialist_files']:
        assert blob(a.originals/x['local'])==x['blob'],x['local']
    subprocess.run([sys.executable,'-B',str(a.common/'count.py'),str(a.previous),str(a.progress)],check=True)
    seen={json.loads(p.read_text())['id'] for p in a.specialist.glob('EX*.json')}
    assert seen=={r['id'] for r in rows(a.common/'bridges.tsv')}
    counts=r['tests']
    certificates = [a.specialist / name for name in ('certificates.json', 'solvers.json')]
    certificates = [p for p in certificates if p.is_file()]
    assert len(certificates) <= 1
    if certificates:
        checks=json.loads(certificates[0].read_text())
        assert len(checks)==counts['smt']
        assert all(c['smt'] in ('sat','unsat') for c in checks)
        cnf=[c for c in checks if c.get('finite')]
        assert len(cnf)==counts['sat']
        assert all(c['finite']['result']==c['smt'] for c in cnf)
        assert all(c['finite']['checked_rup']>0 for c in cnf if c['smt']=='unsat')
        print('solvers',dict(Counter(c['smt'] for c in checks)),len(cnf),'SAT certificates')
    else:
        assert counts['smt']==counts['sat']==0
    if (a.specialist/'benchmark.json').exists():
        for r0 in json.loads((a.specialist/'benchmark.json').read_text()):
            for row in r0['methods'].values():
                samples=row['samples_ns']
                assert len(samples)==7 and row['median_ns']==statistics.median(samples)
    gate=json.loads((ROOT/'gate.json').read_text())
    assert gate['lean']['status']==gate['cadical']['status']=='passed'
    assert gate['versions_and_integrity']['artifacts']==3860
    audit=(a.common/'audit.log').read_text().splitlines()
    assert sum(int(l.split()[2]) for l in audit)==counts['lean']
    assert all(l.endswith('negative rejected') for l in audit)
    print('passed',total,'new blobs',len(r['original_specialist_files']),'original blobs',len(seen),'new ID links')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    main()
