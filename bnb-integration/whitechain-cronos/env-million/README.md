# Dedicated zero-cost execution environment / 100万件検証環境 (2026-12-26 JST)

## Status and scope
C++20 (g++ 14.2.0), Node 24.24.0 with existing TS and WASM kernel, Python 3.12.16 and OpenSSL KECCAK-256 are executable here. Rust candidate is dependency-free but compiler/stdlib unavailable. Lean candidate is uncompiled; previously sealed environment not present at its documented path. Crypto.com official @crypto.com/facilitator-client@1.0.4 was attempted in a separate directory with npm install --offline --ignore-scripts --no-audit --no-fund and failed ENOTCACHED; import fails. No substitute package, paid tool, external download, live RPC, signing or actual payments. Dedicated environment is a reproducible runner, not a permanently running VM. To enable missing components, supply preprovisioned trusted Rust compiler+stdlib, existing sealed Lean environment, and verified offline npm cache containing official package and dependencies. No automatic installation from network.

## Reproduce
From integration repo root at this commit, obtain phase2-input and phase3-input according to ../phase2/README.md and ../phase3/README.md. The original specialist repo is authoritative. The runner verifies existing lab/sdk.js Git blob (1e3743ac7f04c6cdb3bd52ac6465ff8d832bf211); proof loader verifies exact pinned input Git blobs. It never rewrites stored result files.
```sh
# C++ / JS / WASM and bounded checks, plus SDK offline availability probe
sh bnb-integration/whitechain-cronos/env-million/run.sh /path/to/phase2-input /path/to/phase3-input /path/to/new-work-directory
# Optional already installed Rust and sealed Lean prerequisites:
export RUSTC=/path/to/real/rustc
export VEYG_RESEARCH_ENV=/path/to/sealed/research-env
sh bnb-integration/whitechain-cronos/env-million/run.sh /path/to/phase2-input /path/to/phase3-input /path/to/another-new-work-directory
```
Rust native binary, if compiled, joins the same benchmark and boundary-check harness; this source has not been compiled here. Lean gate used before any new candidate compilation; inspect actual axiom log and no sorry/admit before promoting theorem. Official SDK import checks availability only, not network functionality; no SDK performance comparison claim. Existing npm cache is not automatically trusted for a production deployment; lock and provenance must be checked before use. The fresh local runner was actually executed end-to-end for available tools and reproduced identical data receipt and outputs. No new formal theorem is claimed.

## Actual data / benchmark
21 distinct archived Ethereum execution headers and 357 account/storage proof paths cryptographically checked (98 distinct numerical values). Source files pinned by previous phase at specialist commit 29a67277b0772bbad711c96470b2b8f4bc5677ab. These are Ethereum control values, not Whitechain or Cronos payment records. Construct **1,000,000 rows per workload** by deterministic repetition. Wide uses exact original 256-bit balance/storage values, narrow uses value mod 1001; the narrow projection is a synthetic workload derived from real source data. No claim of one million unique on-chain observations or one million independent cryptographic proof verifications. Both acceptance and budget denial occur: wide 705,884 accepted, narrow 705,877 accepted. Values/end budget/out bytes checked against independent Python arbitrary-precision oracle.

Full fresh-process startup + binary file input/output + arithmetic-only reservation kernel; 7 trials per engine per mode, rotating order. The existing lab TS/WASM narrow classifier is unchanged; wide baseline is streaming BigInt reference, not Crypto.com official SDK. C++ optimized fixed 4-word uint256 update and uint32 kernel use bounded 64KiB buffers and native little-endian copying (unsupported endian rejected). All result SHA-256 matched the oracle; 132 wide boundary/random batches (8,204 rows), malformed file rejection and 59,049 bounded budget sequences also passed. Observer: local host; no privacy, authentication, persistent replay or actual payment claim.

### Results (repeatability and measurement scope)
| run | wide BigInt / C++ speed ratio | wide per-exec VmHWM reduction |
|---|---:|---:|
| optimized first | 23.20x | 96.35% |
| optimized repeat | 22.71x | 96.32% |
| fresh runner reproduction | 24.38x | 96.33% |

Wide arithmetic kernel meets 20x median and 90% reduction of process-local Linux /proc/self/status VmHWM in 3 runs. **Not** a full SDK, stable worst-case or end-to-end payment achievement. Narrow C++ ratios vs TS 12.52x/17.61x/24.72x and vs WASM 13.33x/16.67x/28.99x; not stable 20x. Native vs Node includes runtime startup/memory differences. Both Linux per-exec VmHWM and parent wait4 ru_maxrss are retained: wait4 includes inherited high watermark from Python launcher on this host (wide reduction ~71%, not 90%). Do not conflate the metrics. First unoptimized version (kernel-reference.cpp) gave only 6.86x wide and 71% wait4 RSS reduction. Initial JS did not output VmHWM and initial output receipt has no such field. No per-trial 20x guarantee. Disk I/O local cached files, not network or JSON processing; no comparison with durable SQLite or authenticated SDK request. Each full file and output digest verified outside timing, input and output actual I/O inside measured process. Native memory read uses /proc status as of end of computation; wait4 is also captured to show differing accounting.

## Remaining
1. Whitechain actual proof and L1 accepted output dataset unavailable; real network verification not run.
2. Rust compilation/measurements and Lean proof audit await trusted offline toolchain.
3. Crypto.com SDK cache/import unavailable; official SDK same-scope comparison pending.
4. Narrow all-condition 20x, full JSON/crypto/ledger/remote SDK performance and 90% on comparable memory boundary remain unresolved.

日本語: 専用再現環境を構築し、実データを起点とする100万件×2条件でC++・既存TS・WASMを照合した。256ビット予算演算のみ、ファイル入出力・起動込み中央値20倍、実行プロセス内VmHWM90%以上削減を3回確認。Rust・Lean・公式SDKは取得制限とキャッシュ不足で導入未了。全SDK、独立100万証明、実決済、高負荷全条件の達成とは扱わない。料金発生なし。
