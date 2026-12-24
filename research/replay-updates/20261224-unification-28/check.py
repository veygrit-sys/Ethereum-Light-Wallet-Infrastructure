"""Validate exact joins and pinned blob identities offline."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def blob(path):
    data=path.read_bytes()
    return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()


def load_tsv(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter='\t'))


def main():
    parser=argparse.ArgumentParser()
    for path in ['common','specialist','prior','prev','progress']:
        parser.add_argument(path,type=Path)
    args=parser.parse_args()
    r=json.loads((ROOT/'receipt.json').read_text())
    assert len(r['baseline']['sources'])==3 
    assert blob(args.progress)==r['original_progress']['blob']
    for key,value in r['prior_coverage'].items():
        assert blob(args.prev/f'{key}.tsv')==value
    total=0
    for folder,pins in zip((args.common,args.specialist),r['upstream']):
        for row in pins['files']:
            assert blob(folder/Path(row['path']).name)==row['blob'],row['path']
            total+=1
    for row in r['original_specialist_files']:
        file=row['local']
        assert blob(args.prior/file)==row['blob'],file
    subprocess.run([sys.executable,'-B',str(args.common/'count.py'),str(args.prev),str(args.progress)],check=True)
    expected={r['id'] for r in load_tsv(args.common/'bridges.tsv')}
    seen={json.loads(p.read_text())['id'] for p in args.specialist.glob('EX*.json')}
    assert expected==seen and len(expected)==8
    cases=json.loads((args.specialist/'certificates.json').read_text())
    assert len(cases)==4
    assert Counter(c['smt'] for c in cases)=={'sat':2,'unsat':2}
    sat=[c for c in cases if c['finite'] is not None]
    assert Counter(c['finite']['result'] for c in sat)=={'sat':2,'unsat':2}
    for case in sat:
        assert case['id'] in ('EX20-010','EX20-025') and case['smt']==case['finite']['result']
        if case['smt']=='unsat':
            assert case['finite']['checked_rup']>0
    for batch in json.loads((args.specialist/'benchmark.json').read_text()):
        for m in batch['methods'].values():
            assert len(m['samples_ns'])==7 and m['median_ns']==statistics.median(m['samples_ns'])
    gate=json.loads((ROOT/'gate.json').read_text())
    assert gate['lean']['status']==gate['cadical']['status']=='passed'
    assert gate['versions_and_integrity']['artifacts']==3860
    audit=(args.common/'audit.log').read_text().splitlines()
    assert len(audit)==1 and sum(int(l.split()[2]) for l in audit)==7
    assert all(l.endswith('negative rejected') for l in audit)
    print('passed',total,'new blobs',len(r['original_specialist_files']),'original blobs',len(seen),'new ID links')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    main()
