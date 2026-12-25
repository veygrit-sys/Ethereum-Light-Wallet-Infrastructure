# Supplemental in-process measurements

Reproduce from this directory with `python3 collect.py rerun.csv`. The script checks the local dependency pins, creates a new file, and rejects SDK changes during collection. No network or funds are required.

Each cell uses eight fresh Node processes, alternating amount order and rotating method order. Each process performs five untimed warmups, then times one operation. Input is 100,000 ascending decimal IDs on chain 56, one recipient, exact total cap, and units of 1 or `1 + (43*i) % 97`. Each measured result is checked outside the timer. History validation expands all records and compares every decision, exact BigInt-derived balance, and reserved field. Indexed reads check all decisions. Encoding checks every ID, amount, and the policy header. The fixture is synthetic, all accepted.

- **review** checks all JS rows with a warm scratch pool. **release** includes dropping that pool and rechecking all rows.
- **encode** builds a BPE1 frame. **borrow** and **copy** validate prebuilt frames and return histories. Borrowing requires a stable aligned buffer. The input JS rows remain resident.
- **atAll** visits each history position exactly once in permuted order, retaining the decisions. **materialize** builds a full JS result in order from an existing history.
- **append** validates 1,000 new rows after a separately checked 99,000-row history. Each trial starts with that same logical prefix. Reusing prior work and rechecking 100,000 rows are different workloads. A duplicate, failed ordering or budget test can force a full replay. No ratio here establishes a speedup over any external SDK.

The process high-water RSS was sampled immediately after timing, before measured-output checks. It includes runtime startup, fixtures, any prechecks, warmups, and GC effects. It cannot isolate memory attributable to an operation. The CSV also records retained scratch bytes and checkpoint bytes, excluding object overhead and borrowed rows. Dropping the pool releases its JS reference and does not guarantee immediate RSS reduction.

## Local medians and peaks

Linux x86_64, Node v24.24.0, SDK SHA-256 `04eff5a5304680a8a5d89b91ea5a65bc3e564c2431d1e38b523ec9beae7bb8a3`. All 128 measured outputs passed. Columns pair fixed and variable amounts in that order. RSS columns use KiB per process.

| Operation | Median ms | Median process peak | Largest process peak |
| --- | ---: | ---: | ---: |
| review | 1.7788 / 2.1671 | 62214 / 63430 | 62664 / 63944 |
| release | 2.0932 / 2.0287 | 62276 / 63496 | 62536 / 63712 |
| encode | 2.5496 / 2.8214 | 66870 / 67794 | 67420 / 68192 |
| borrow | 0.4523 / 0.4965 | 63780 / 64512 | 64064 / 64908 |
| copy | 0.7772 / 0.7358 | 67960 / 68634 | 68352 / 69180 |
| atAll | 7.0397 / 42.3135 | 113190 / 115596 | 114176 / 117996 |
| materialize | 6.2535 / 8.1980 | 117716 / 121616 | 118268 / 123460 |
| append | 0.0245 / 0.0464 | 80004 / 84338 | 80640 / 85420 |

The variable-amount history stores 12,504 bytes of checkpoints. Fixed amounts use a formula with zero checkpoint bytes. Variable-amount indexed reads may rescan up to 64 amounts per query. For reading every result, sequential expansion was faster in both local workloads. Reusing scratch showed no consistent time advantage across workloads. These separate timings do not add up to a measured end-to-end result.
