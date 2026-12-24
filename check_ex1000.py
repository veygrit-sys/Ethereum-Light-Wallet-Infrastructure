"""Recount the dated EX1000 dispositions offline. This does not check proofs."""
from collections import Counter
from pathlib import Path
import argparse
import csv
import hashlib
import io
import json
import subprocess

COMMIT = '04765d56ce7bbe27e4994ffca736af83b56f60ea'
PINS = {
    "research/ex1000/p1/finish-0750.json": "43113b06a1bcd8e97b99b8c4b611b64cffe4c914",
    "research/ex1000/progress.tsv": "d70b6f83f47304a9aac57eba38c0e777293bb329",
    "research/ex1000/questions-1.tsv": "a6f9c14128ecd68452c5d38638576cd6f3288826",
    "research/ex1000/questions-2.tsv": "0d259f25f45fd465492593322e9f047cd047745b",
    "research/ex1000/questions-3.tsv": "08c3925236980f5d0e40eacee6bab422ea8a2b22",
    "research/ex1000/questions-4.tsv": "1a26e4b327da576dc9226c0449f79b0ffd423600",
    "research/ex1000/questions-5.tsv": "783c6950e9ab7bf1c07977371da9f34aa83087bc"
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def audit(files):
    questions, states = {}, {}
    for i in range(1, 6):
        for row in files[f'questions-{i}.tsv']:
            key = row['id']
            require(key and key not in questions, 'duplicate or empty question')
            questions[key] = row
    history = files['progress.tsv']
    for row in history:
        require(row['id'] in questions and row['evidence'].strip(), 'missing source or unknown ID')
        states[row['id']] = row['state']
    require(len(questions) == len(states) == 1000 and len(history) == 1004, 'coverage mismatch')
    receipt = files['finish-0750.json']
    require(Counter(states.values()) == receipt['total'] and receipt['remaining'] == 0, 'total mismatch')
    for field in ('priority', 'owner'):
        for group in sorted({q[field] for q in questions.values()}):
            counts = Counter(states[k] for k,q in questions.items() if q[field] == group)
            if field == 'priority':
                require(counts == receipt[group], 'priority mismatch')
            print(group, sum(counts.values()), dict(sorted(counts.items())))
    print('PASS 1000 final IDs from 1004 rows', receipt['total'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--repo', type=Path, help='Ethereum-research checkout including the pinned commit')
    source.add_argument('--snapshot', type=Path, help='extracted archive root of the pinned revision')
    args = parser.parse_args()
    files = {}
    for path, sha in PINS.items():
        data = (subprocess.check_output(['git','-C',str(args.repo),'show',COMMIT+':'+path])
                if args.repo else (args.snapshot/path).read_bytes())
        require(hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest() == sha, 'changed input: '+path)
        files[Path(path).name] = (json.loads(data) if path.endswith('.json') else
            list(csv.DictReader(io.StringIO(data.decode('utf8')), delimiter='\t', quoting=csv.QUOTE_NONE)))
    audit(files)


if __name__ == '__main__':
    main()
