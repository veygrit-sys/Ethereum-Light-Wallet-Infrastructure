# Numeric batch experiments

From this directory, on Linux little-endian x86-64, set LLVM_BIN to a directory containing clang with wasm32 and ld.lld. Run `LLVM_BIN=/path/to/llvm/bin sh check.sh` with g++, Python 3 (assertions on), and Node. It replaces report.json after checks. Build files are temporary. AVX2 is conditional on CPU support. The optional Rust implementation is compiled as a cdylib and tested when rustc is on PATH. Rust was unavailable here. Its source remains unverified.

## Domain and correctness

This is a numeric stage for one validated, in-scope, single-recipient policy with unique ascending uint32 IDs. The caller must verify the policy, scope, time, exact width of every input before conversion, and capacity and ownership of disjoint initialized arrays. Each amount must be positive uint32 and within a uint32 single cap. The budget is uint64. Given uint32 length, even the largest possible sum fits uint64. The caller must route wider inputs and rejected batches through the full reviewer.

Return 0 leaves both output arrays untouched. Return 1 writes a uint8 acceptance flag and uint64 remaining balance at each position. Fixed mode validates the constant a and accepts the first min(n, floor(budget/a)) entries. Varying mode (fixed parameter zero) sums the batch and, if affordable, emits inclusive prefix balances. Otherwise it considers every payment in order, retaining the budget at any rejection. AVX2 validates eight IDs and amounts at once and scans four widened amounts per vector. WASM uses the portable C++ path.

A Python integer oracle checked 1,301 seeded vectors for each measured implementation. Cases include empty batches, uint32 and uint64 bounds, lane tails, duplicates, reversed order, invalid amounts, fixed mismatches, and later acceptance after a hold. For the 458 valid batches, against-sdk.mjs also checks 14,827 positions against the existing allfit detailed reviewer, projecting its results to the two numeric columns. This is finite differential testing. The machine code has no formal equivalence certificate.

## Measurement boundary

For 100,000 ascending IDs from zero, fixed amount 1 or varying 1 + (43i mod 97), single cap 97, exact total budget. Each configuration runs in a fresh process with preallocated arrays, 5 warmups and 31 samples in a fixed order. Timings include the ctypes or WASM call. Resident mode reads and writes the arrays directly. Copy mode additionally transfers both inputs (800,000 bytes) and both outputs (900,000 bytes), doubling raw array storage from 1.7 MB to 3.4 MB. The driver checks the terminal result after each sample and all rows after the loop. p95 is sorted observation 30 of 31.

Peak RSS in KiB includes the runtime and may reflect inherited process high-water marks. Treat timings as noisy, particularly when copy medians undercut resident medians. These tests omit JSON parsing, policy validation, row construction, allocation, wire encoding and external I/O. They do not establish any end-to-end SDK speedup. See report.json for raw times, compiler versions and coverage.
