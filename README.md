# Ethereum Light Wallet Infrastructure

A reproducible integration research hub for proof compression, offline recovery and query privacy. The specialist repositories remain the source of truth. This is not a production wallet or a claim of submission readiness.

## Ethereum RPC working paper · v3.15 · 2026-12-25

[English · 178 pages](paper/Ethereum_Light_Wallet_Paper_EN.pdf) · [日本語 · 178ページ](paper/Ethereum_Light_Wallet_Paper_JA.pdf) · [Versions and checksums / 版と検証情報](paper/)

*Request-Rate Privacy and Optimal Causal Scheduling for Ethereum RPC* examines how often a wallet can skip transmissions while limiting what an observer can infer about its request rate.

## Light wallet lab 2

[English quick start](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/tree/b55ed7481a25af7149fcc1c10c7b454f26639528/lab) · [Download the HTML](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/raw/b55ed7481a25af7149fcc1c10c7b454f26639528/lab/index.html) · [All 360 trials](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/b55ed7481a25af7149fcc1c10c7b454f26639528/lab/results.csv) · [Local SDK](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/b55ed7481a25af7149fcc1c10c7b454f26639528/lab/USAGE.md)

Open the file locally to restore real archived proofs, vary the privacy budget and run TypeScript and Wasm benchmarks. Timings for reservation flags and detailed JSON have different contracts. The HTML works without a server or account.

## Try the offline lab

[Open the English guide](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/tree/847dd211e636eb0ef7af0ffbf1437bb842564a8d/reviewer) · [Download the standalone HTML](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/raw/847dd211e636eb0ef7af0ffbf1437bb842564a8d/reviewer/index.html) · [Review all SDK results](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/847dd211e636eb0ef7af0ffbf1437bb842564a8d/reviewer/summary.txt)

Save the HTML and open it locally. Run synthetic BSC and opBNB budget checks, compare 88 saved BNB SDK trials or explore Ethereum proof sizes. No wallet or API key is needed. The browser reference and the SDK benchmark are separate. The candidate did not beat SDK reserve alone.

## Verify the archived 12-page study / 旧版（12ページ）の追試

[English paper](paper/archive/light-wallet-12p/Ethereum_Light_Wallet_Paper_EN.pdf) · [日本語論文](paper/archive/light-wallet-12p/Ethereum_Light_Wallet_Paper_JA.pdf) · [Reproduction guide / 追試手順](paper/) · [CSV](paper/data/)

```sh
python3 -B check_paper.py --tables-only
```

Start with Python 3.10+ alone. Expect 640 cache cases and 52 → 2 wins on held-out A at an assumed 50% retry rate. For actual proof decoding, run `python3 -B check_paper.py` with Node.js 24 and PyCryptodome. The standalone verifier checks 142 archived Helios fields across two blocks.

上記は集計の検算です。証明の復元とウォレットの読取り判定まで確認する場合は、専門2件を隣に配置して `python3 -B check_paper.py --checkout-root ..` を実行してください。100万口座は合成試験記録を再集計します。

## EX1000 final dispositions / 1,000問の最終判定 · 2026-12-24

| Priority | Proved under stated assumptions | Bounded | Refuted | Total |
|---|---:|---:|---:|---:|
| P0 | 175 | 189 | 86 | 450 |
| P1 | 222 | 223 | 105 | 550 |
| Total | 397 | 412 | 191 | 1,000 |

[Handoff and 17 candidates](https://github.com/veygrit-sys/Ethereum-research/blob/04765d56ce7bbe27e4994ffca736af83b56f60ea/research/ex1000/handoff-20261224.md) · [Offline recount](check_ex1000.py) · [Integration status](research/current.md)

With access to the separate Ethereum-research repository, run one of the following from this root. The first reads Git objects without switching branches. The second accepts the extracted [pinned archive](https://github.com/veygrit-sys/Ethereum-research/archive/04765d56ce7bbe27e4994ffca736af83b56f60ea.zip).

```sh
python3 -B check_ex1000.py --repo ../Ethereum-research
python3 -B check_ex1000.py --snapshot /path/to/extracted-repository
```

The checker verifies seven Git blob IDs, joins five question files to 1,004 history rows by ID and checks final dispositions against the archived counts. This recount does not rerun proofs or establish novelty. The archived 12-page study remains a separate two-block experiment. Full specialist replay through check_paper.py compares all 640 unpadded frame sizes with cache.csv by design, target, cache width and subset ID.

原票5件、履歴、最終集計を固定し、同じIDは最終判定のみを集計します。限定検証412問と反証191問を一般証明に含めません。次の候補は一般定理化・理論統一・先行研究との照合です。P2は未着手です。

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

## Feedback workflow

1. Pin sources when they change; inspect their assumptions and run relevant regression tests.
2. Assign each new integration result or falsified conjecture one stable LW ID. Do not count the same result as separate discoveries in multiple reports.
3. Return the ID, tested commit, evidence and acceptance criteria to the owning repository. Mark returned, resolved and independently reproduced separately.
4. On specialist fixes, repin and rerun. Never promote a bounded test to a theorem, or a theorem in a reduced model to a production guarantee.
5. Prefer Report 6 first; then reconcile 1/5 and 2, using 4/7 to evaluate tradeoffs. Existing scheduled research is not started or duplicated by this repository.

## Current research snapshot — 2026-12-23

See [current snapshot and scope](research/current.md), [latest verification](research/verification_latest.json), and [solver evidence](research/ex_solver_checks.json). EX1000's authoritative queue and progress are kept at [Ethereum-research/research/ex1000](https://github.com/veygrit-sys/Ethereum-research/tree/main/research/ex1000), not duplicated here. The original verification and receipt files remain historical records. To replay the additional independent SAT/SMT checks, add `--solvers` to verify.py (requires SymPy and libz3). Source file hashes are checked before upstream execution. A regular run without explicit source inputs does not claim replay of upstream results.


## Executable Lean/SAT/SMT gate

[Offline verification environment](research/verification-env/README.md) pins Lean 4.30.0, Mathlib and eight dependencies. The local audit reproduced 284 Report 6 declarations exactly, plus four compiled bounded-model lemmas and SAT/SMT cross-checks. See [actual results](research/verification-env/environment-result.json) and [fresh reconstruction](research/verification-env/rebuild-result.json). Use it in existing research tasks; the environment is not guaranteed to persist on a new executor.

## Notation research and mathematical contracts

[Fixed Ethereum/BNB research docket](https://github.com/veygrit-sys/Mathematical-Symbols-Newstar/tree/f73668e11dec190fae1e8287f61294b0f14047dc/notation/changes/20261225-wallet) — pre-adoption review, not new mathematical discoveries. It links exact ordered budget reservation, full-context verifier reuse, proof sharing, and work/memory/privacy constraints to standard mathematics. The 13 Std Lean declarations, synthetic finite checks and CPU-only Python benchmark have their own evidence scope. In particular, rejected-only input regressed; the SDK, I/O, actual proof and browser experiments are separate. Existing specialist repositories and EX1000 remain authoritative. Continue in the existing hourly research loop; use the sealed gate when available. No change to the paper or adopted notation on this basis alone.
