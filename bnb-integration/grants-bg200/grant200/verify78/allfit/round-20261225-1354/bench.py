"""Use fresh processes and rotate method order for every comparison."""
import itertools
import json
import subprocess
import sys

mode = sys.argv[1]
if mode == 'main':
    workloads = list(itertools.product(('unit', 'varied'), ('decimal', 'opaque'), ('all',), ('core',)))
    methods = ('sdk', 'sdk-detailed', 'old', 'new', 'compact')
    repeats = (12, 4)
elif mode == 'split':
    workloads = list(itertools.product(('unit', 'varied'), ('decimal',), ('all',), ('core',)))
    methods = ('sdk', 'old', 'new', 'split')
    repeats = (8, 4)
elif mode == 'io':
    workloads = list(itertools.product(('unit', 'varied'), ('decimal',), ('all',), ('io',)))
    methods = ('sdk-detailed', 'old', 'new')
    repeats = (4, 4)
else:
    workloads = list(itertools.product(('varied',), ('decimal',), ('half', 'late'), ('core',)))
    methods = ('old', 'new')
    repeats = (4, 4)

for rep in range(max(repeats)):
    for offset in range(len(workloads)):
        index = (rep + offset) % len(workloads)
        factors = workloads[index]
        if rep >= repeats[int(factors[1] == 'opaque')]:
            continue
        for position in range(len(methods)):
            method = methods[(position + rep + index) % len(methods)]
            run = json.loads(subprocess.check_output(['node', 'worker-split.mjs' if mode == 'split' else 'worker.mjs', method, *factors]))
            print(json.dumps({'rep': rep, 'position': position, **run}), flush=True)
