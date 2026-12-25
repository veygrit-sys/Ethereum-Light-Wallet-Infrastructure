# Bounded ID lookup

The table borrows immutable byte views into one JSON batch. The caller must keep the entire buffer and all additional borrowed strings immutable until destruction. The generic index can represent an empty key. Eligibility remains a separate policy check.

A bucket has eight slots in 64 bytes. A multiply and shift routes each key to a primary bucket so table length need not be a power of two. Up to four adjacent buckets are searched with wraparound. Matching tags require both equal lengths and equal full bytes. Each insertion consumes the first available slot. Without deletion, an entry in a later bucket cannot become hidden by a new hole. Unpackable references can spill before all probe buckets fill. A persistent flag prevents such entries from being overlooked.

This is a non-cryptographic routing function for local trusted fixtures. For 1–16 bytes it mixes overlapping endpoint words covering the whole key. Longer keys use the standard library hash. An unusually concentrated input can increase memory consumption and cause slow overflow-set lookups. Only the primary table and the number of probes to that table are bounded. No worst-case constant-time or peak-RSS guarantee is made.

## Matched comparison

For each workload, the code constructs 100,000 views in a stable arena at sparse offsets. It includes repetitions and simulates conditional admissions. Two warmup pairs precede 24 measured pairs in alternating order. Each timing includes construction, membership, insertion, decision-byte stores and destruction. Each complete result is compared with an independently generated set-based reference. JSON parsing, decimal arithmetic, file I/O, SDK calls and policy evaluation are excluded.

| Input generator | Earlier index median ms | This index median ms | Median ratio | Faster pairs | Spilled keys |
|---|---:|---:|---:|---:|---:|
| Short multilingual IDs | 2.8578 | 2.1355 | 1.338 | 24/24 | 0 |
| Long multilingual IDs | 4.2814 | 3.9580 | 1.082 | 13/24 | 0 |
| Payment prefix, random digits | 3.2529 | 2.5661 | 1.268 | 20/24 | 1 |

The earlier array used 2,097,152 bytes at the 100,000-row estimate. The current array uses 1,280,064 bytes at this estimate. These are storage sizes, excluding allocator metadata, overflow sets, input and outputs. Real scans use an estimate derived from input length. Ratios are specific to these local ID microbenchmarks and cannot be multiplied by an SDK speedup.

Run `sh check.sh` for the existing UTF-8 and collision checks using SIMD and scalar builds. The checks compare all 445,170 probes, including identical hashes and identical tags across buckets. Use `python3 -B audit.py` for the archived times. For a new matched run use `sh check.sh fresh.csv` then `python3 -B audit.py fresh.csv`. The raw benchmark refuses to overwrite an existing file.

## Lean proof

Set `LEAN` to the local Lean 4.30 executable and run `sh proof.sh` to replay the nine proofs in [Bounded.lean](Bounded.lean) and check the archived [dependencies](axioms.txt). Each route is a fixed list of slots for an exact abstract label. The four-bucket route has 32 positions, including wraparound, with no assumption of distinct positions or collision-free hashing. Each nonempty bucket prefix is probed in order. Insertion into the first vacant slot preserves existing hits and fully occupied routes. Exact spill membership can be skipped only when a hole exists and no earlier unpackable admission requires checking spill. For every list of accepted labels, stored newest first, `exactHistory` recovers reference membership. It allows arbitrary choices of packability. The special empty-key field is outside the nonempty payment ID model.

The proof relies on exact label comparisons. Matching tags in the concrete table only filter candidates and byte comparisons determine identity. This result covers insertion-only membership. It does not certify JSON decoding, raw memory offsets, SIMD instructions, host hash code, the payment policy or machine code.
