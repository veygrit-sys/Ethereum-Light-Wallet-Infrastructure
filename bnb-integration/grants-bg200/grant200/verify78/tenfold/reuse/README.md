# Matched caller-owned binary output

This supplemental trial keeps the original 100,000-row synthetic BPE1 inputs and BPR1 response bytes. Both sides receive a separate, preallocated, pre-touched output slab, initially filled with 0xa5. Each call validates the frame, rewrites the header, clears all decision codes, copies the full input into the response, and writes every balance. A comparison against the original measured SHA-256 digest and a field-by-field check run after timing. The timer excludes encoding the input, allocating the slab and expanding the response. There is no network, disk or ledger I/O in this timed interval.

The SDK side keeps the original tracker, fixed-address lookup shim and per-row reserve calls. The candidate requires IDs exactly 0 through n−1 and safe integer budget limits. For a uint32 amount, the unsigned predecessor is below min(single, 2³²−1) precisely when the amount is positive and within the per-row bound. The loop checks remaining capacity before subtraction. Any rejected guard for an individual row calls the existing packed implementation on the complete input and overwrites all tentative output. The original packed API's large-budget restriction remains.

Use only a plain, dedicated fixed-size Uint8Array with immutable, separate input storage. Prior responses are invalid after reusing their slab. Distinct callers need distinct output slabs. Testing uses both zero and all-ones poison patterns, exact byte comparison, full expanded decisions, duplicate and shuffled IDs, budget failures and malformed buffers.

Run `node tests.mjs` for local checks. Use `python3 trial.py` to audit saved measurements. To repeat from this folder with the original pinned tracker files available, run `python3 trial.py --run rerun.csv`. A temporary worker derived from the parent worker is deleted upon exit. Every trial uses a fresh Node process, three 1,000-row warmups, and either zero or eight extra full-size warmups for binary or steady mode respectively. Twelve matched pairs alternate order per workload. Peak RSS includes fixture construction, the output slab, runtime and warmups. The nearest-rank p95 from twelve trials equals the maximum. Ratios divide the two time medians. Pair wins count direct comparisons.

## Local results

Node v24.24.0, Linux x86_64. All 96 measurements matched the original output sizes and SHA-256 digests. All four comparisons favored reuse with the specialized loop in 12 of 12 pairs. Each median ratio fell below 10×. Measured results apply to this synthetic batch and do not establish a general advantage across other inputs, JSON processing or complete transaction execution.

| Mode | Amount | SDK median ms | Candidate median ms | Ratio | Pairs ≥10× | SDK / candidate maximum RSS KiB |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Binary | Fixed | 12.144420 | 3.813382 | 3.18× | 1/12 | 91,152 / 77,776 |
| Binary | Variable | 10.693397 | 3.606991 | 2.96× | 2/12 | 89,824 / 77,720 |
| Steady | Fixed | 5.000132 | 0.508640 | 9.83× | 6/12 | 105,160 / 78,136 |
| Steady | Variable | 4.295597 | 0.506226 | 8.49× | 4/12 | 105,264 / 78,196 |

The separate equivalence suite covers 105 batches containing 92,772 input positions and 13 malformed calls. All checks passed. See `qa.json`, `samples.csv` and `results.csv`.
