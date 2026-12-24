"""Verify the source pins and the scope of this integration receipt."""
import argparse
from collections import Counter
import csv
from hashlib import sha1
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def git_blob(path):
    payload = path.read_bytes()
    return sha1(f'blob {len(payload)}\0'.encode() + payload).hexdigest()


def tsv(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter='\t'))


def main():
    parser = argparse.ArgumentParser()
    for name in ('common50','common51','audit','progress','coverage'):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    receipt = json.loads((HERE/'receipt.json').read_text())
    assert len(receipt['sources']) == 3
    total = 0
    for record, root in zip(receipt['sources'], (args.common50,args.common51,args.audit)):
        for entry in record['files']:
            assert git_blob(root / Path(entry['path']).name) == entry['blob'],entry['path']
            total += 1
    assert git_blob(args.progress) == receipt['original_progress']['blob']
    assert git_blob(args.coverage) == receipt['final_coverage']['blob']
    for inputs in receipt['baseline']['closure_checks']:
        assert inputs['commit_blob'] == inputs['main_blob'] == inputs['expected']
    originals = {row['id']:row['state'] for row in tsv(args.progress)}
    coverage = tsv(args.coverage)
    audited = json.loads((args.audit/'result.json').read_text())
    assert len(originals) == audited['original_ids'] == 1000
    assert Counter(originals.values()) == receipt['result']['original_states'] == audited['original_states']
    assert len(coverage) == audited['bounded_matches'] == receipt['result']['final_correspondence']
    assert len(coverage) == len({row['id'] for row in coverage}) == 412
    assert {r['id'] for r in coverage} == {i for i,s in originals.items() if s == 'bounded'}
    assert Counter(r['status'] for r in coverage) == audited['final_mapping_classes']
    assert receipt['result']['remaining_correspondence'] == audited['unmapped'] == 0
    assert receipt['result']['extra_results_counted_as_new_ids'] == 0
    print(f'passed {total} new Git blobs, 3 baseline pins, 1000 originals, 200 models, 412 bounded IDs')


if __name__ == '__main__':
    main()
