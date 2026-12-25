# Exact byte IDs and 256-bit budget arithmetic

The archived run measures **C++ only**. Neither a local Rust compiler nor the GCC Rust front end was installed. The Rust source has not been compiled or tested. A paired run requires an installed Rust 2021 compiler and its standard library. No Rust time or relative speed is estimated.

| 100,000 requests | Accepted | C++ median, ms | C++ p95, ms |
|---|---:|---:|---:|
| Fixed, all fit | 100,000 | 4.482 | 5.436 |
| Fixed, mixed | 71,000 | 3.991 | 4.220 |
| Varying, all fit | 100,000 | 4.453 | 5.911 |
| Varying, mixed | 71,005 | 3.455 | 5.172 |

These are local in-memory timings. Each call covers the foreign function interface, allocation and destruction of a row index, complete byte comparisons for collisions, policy flags, accepted-ID replay checks, unsigned debits and every balance and reason write. Inputs are already decoded, and the caller precomputes allow flags. No JSON parsing, recipient resolution, file output, SDK invocation or peak memory comparison is included. Do not use this table to count stable 20x SDK results.

## Reproduce

Run from this directory on x86-64 Linux, with Python assertions enabled and g++ available. Temporary shared objects live in a fresh disposable directory. Compilers run with standard -O3 or opt-level=3, without target-specific flags or external packages. Both sources are pinned by SHA-256. To recheck the archived samples, or measure fresh C++ timings locally, run

```sh
python3 -B audit.py
python3 -B run.py --cpp-smoke > new-cpp.json && python3 -B audit.py new-cpp.json
```

For a new paired run use the actual installed rustc binary. A rustup shim is refused so an offline run cannot trigger installation. Missing Rust yields exit 2 and a single machine-readable status. Save the paired result separately from the C++ receipt.

```sh
export RUSTC=/absolute/path/to/rustc
python3 -B run.py > new-pairs.json && python3 -B audit.py new-pairs.json
```

Each case uses both languages in alternating order when Rust is available. After four warmups, 24 calls per implementation are recorded with a monotonic clock. The nearest-rank p95 is the 23rd ordered sample. Python uses integer arithmetic and an exact byte set to check the decisions and all balances after every call. A second check verifies that all input arrays remain unchanged. The audit rebuilds both digests, counts, medians and p95 for each archived case. It does not rerun compilers.

## Inputs and ABI

Fixtures mix UTF-8, quotation marks, zero-padded decimal strings, line breaks, backslashes, embedded zero bytes and UUID-shaped IDs in scrambled order. Amounts multiply 1 or a repeating 1–97 series by 2^231 + 11. Mixed cases retry an ID and reject one recipient in each group of ten. They cap the budget at 71% of the requested sum rounded down. Eligibility is a precomputed bit. An additional 104 batches check held-then-accepted retries, exact duplicates, multiword borrow, maximum uint256, distinct Unicode byte sequences, byte length 1024 and deterministic random values. Each additional batch also checks three malformed arrays.

The internal function review accepts disjoint initialized aligned buffers with the following arguments, in order. The caller must guarantee actual allocation lengths and immutable inputs.

- Concatenated ID bytes, their uint32 byte length, and n+1 uint32 start offsets including the end sentinel. Each ID is 1–1024 opaque bytes. There is no Unicode normalization. The index checks byte equality before declaring a duplicate.
- 4n uint64 amount words, n uint8 allow flags, and uint32 row count n in 1–1,048,576.
- Eight uint64 words for initial budget and single-request limit. Every amount and balance uses four little-endian limbs.
- Output arrays of 4n uint64 balance words and n uint8 status values. Codes 0, 1, 2 and 3 indicate admission, replay, recipient exclusion and budget hold. A denied ID can be used later. Only successful rows debit and enter the index.

Return 1 indicates a complete result. On return 0 discard all outputs. The index uses linear probing with no deletion at load ≤ 0.5. Clustering can cause quadratic work in adversarial input. This microbenchmark accepts trusted local fixtures only and is separate from the general JSON reviewer.
