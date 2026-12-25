"""Summarize all trials, including those with large time outliers."""
from collections import defaultdict
from math import ceil
import csv
import json
from pathlib import Path
from statistics import median
import sys

groups = defaultdict(list)
for name in sys.argv[1:]:
    for line in Path(name).read_text().splitlines():
        row = json.loads(line)
        assert row['mismatches'] == 0
        key = tuple(row[field] for field in
                    ('amountKind', 'idKind', 'workload', 'includeIO', 'method'))
        groups[(name, *key)].append(row)
writer = csv.writer(sys.stdout, lineterminator='\n')
writer.writerow('data amount ids workload timing method runs median_ms p95_ms peak_KiB wins_vs_sdk wins_vs_sdk_detailed'.split())
for key, rows in sorted(groups.items()):
    samples = sorted(r['ms'] for r in rows)
    def wins(method):
        times = {r['rep']: r['ms'] for r in groups.get((*key[:-1], method), [])}
        if not times or key[-1] == method:
            return ''
        return sum(r['ms'] < times[r['rep']] for r in rows)
    writer.writerow((*key, len(rows), round(median(samples), 3), round(samples[ceil(.95 * len(samples)) - 1], 3),
                     max(r['peakKiB'] for r in rows), wins('sdk'), wins('sdk-detailed')))
