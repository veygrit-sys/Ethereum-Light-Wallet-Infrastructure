# Ethereum Light Wallet Infrastructure

A reproducible integration research hub for proof compression, offline recovery and query privacy. The specialist repositories remain the source of truth. This is not a production wallet or a claim of submission readiness.

## Research ownership

| Report | Source of truth | Integration objective |
|---|---|---|
| 1, 5 | [State Proof Compression](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression) | Exact encoding and reconstruction; shared proof bounds |
| 2, 7 | [Wallet Recovery](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery) | Fail-closed recovery and cost/success optimization |
| 6 (P0) | [Query Privacy](https://github.com/veygrit-sys/Ethereum-Query-Privacy) | Explicit observer models and cover cost |
| 4 | [Ethereum Research](https://github.com/veygrit-sys/Ethereum-research) | Tail bounds under stated assumptions |

Report 3 remains a separate deletion-code research track; no dependency is asserted.

- [Pinned evidence](research/sources.json): repository, commit, path and Git blob hash.
- [Integration contracts](docs/architecture.md): trust and proof boundaries.
- [Feedback ledger](research/feedback.json): accountable owners, acceptance criteria and bounded results.
- [Reproduction record](research/verification.json): initial local checks, not independent external review.

Run `python3 -B verify.py` for exact-model and ledger checks. For actual specialist code checks, use `python3 -B verify.py --checkout-root /path/to/siblings` with the pinned commits present in local Git repositories, or `--snapshot-root /path/to/exact/files` with files laid out by repo/path. Python 3.10+, Node.js and a Keccak backend supported by the source codec are needed for specialist checks. No auto-download, paid service or real-network call is performed. Without upstream files, upstream checks are explicitly skipped.

## Archived proof and wallet replay · 24 December 2026

[Results and instructions / 統合試験と再現手順](docs/replay-20261224.md) · [Inputs](research/replay-20261224.inputs.json) · [Recorded output](research/replay-20261224.json)

The offline replay connects the specialist P decoder to the wallet read policy. It checks 142 recorded Helios values across two blocks. The finalized block allowed 71 reads. The other 71 remained on hold. A separate 640-case experiment found that a two-size policy fitted on contiguous caches did not transfer reliably to other subsets.

With the two specialist repositories checked out beside this repository, use the following command.

```sh
python3 -B integration/replay.py --checkout-root ..
```

This optional test uses three pinned blobs. The default model check does not run it. It makes no live RPC calls and treats the archived finality status as input.

## Feedback workflow

1. Pin sources when they change; inspect their assumptions and run relevant regression tests.
2. Assign each new integration result or falsified conjecture one stable LW ID. Do not count the same result as separate discoveries in multiple reports.
3. Return the ID, tested commit, evidence and acceptance criteria to the owning repository. Mark returned, resolved and independently reproduced separately.
4. On specialist fixes, repin and rerun. Never promote a bounded test to a theorem, or a theorem in a reduced model to a production guarantee.
5. Prefer Report 6 first; then reconcile 1/5 and 2, using 4/7 to evaluate tradeoffs. Existing scheduled research is not started or duplicated by this repository.

## Current research snapshot

See [current snapshot and scope](research/current.md), [latest verification](research/verification_latest.json), and [solver evidence](research/ex_solver_checks.json). EX1000's authoritative queue and progress are kept at [Ethereum-research/research/ex1000](https://github.com/veygrit-sys/Ethereum-research/tree/main/research/ex1000), not duplicated here. The original verification and receipt files remain historical records. To replay the additional independent SAT/SMT checks, add `--solvers` to verify.py (requires SymPy and libz3). Source file hashes are checked before upstream execution. A regular run without explicit source inputs does not claim replay of upstream results.


## Executable Lean/SAT/SMT gate

[Offline verification environment](research/verification-env/README.md) pins Lean 4.30.0, Mathlib and eight dependencies. The local audit reproduced 284 Report 6 declarations exactly, plus four compiled bounded-model lemmas and SAT/SMT cross-checks. See [actual results](research/verification-env/environment-result.json) and [fresh reconstruction](research/verification-env/rebuild-result.json). Use it in existing research tasks; the environment is not guaranteed to persist on a new executor.
