# Ethereum RPC · v3.15 · 2026-12-25

[Request-Rate Privacy and Optimal Causal Scheduling for Ethereum RPC](Ethereum_Light_Wallet_Paper_EN.pdf) · 178 pages, working paper

[Ethereum RPCにおける要求率の秘匿と因果的送信方策の最適性](Ethereum_Light_Wallet_Paper_JA.pdf) · 178ページ、未査読

The original PDF links now serve the integrated paper. Run `sha256sum -c SHA256SUMS` in this directory to check both editions. The experiments below cover the archived two-block study only. They do not verify the scheduling theorems in v3.15.

従来のPDFリンクから統合版を開けます。このディレクトリで `sha256sum -c SHA256SUMS` を実行すると新旧両版のファイルを照合できます。以下の追試は旧版の2ブロックの実験が対象で、統合版の送信方策に関する定理は検証対象外です。

## Reproduce the archived study · 旧版（12ページ）の追試

[English PDF](archive/light-wallet-12p/Ethereum_Light_Wallet_Paper_EN.pdf) · [日本語 PDF](archive/light-wallet-12p/Ethereum_Light_Wallet_Paper_JA.pdf) · [Data](data/) · [Expected proof output](proofs/expected-full.json) · [Integration receipt](../research/replay-20261224.json)

From the root of a clean checkout, choose one command. The first two also work in the extracted GitHub ZIP. No live RPC, signing keys, accounts, or paid services are used. A failed comparison returns a nonzero exit status. A skipped test is explicitly marked.

統合リポジトリ直下で以下から1つを実行します。最初の2つはGitHubのZIP展開後も使えます。失敗時はエラー終了し、未実行項目は SKIP と表示します。

| Command | Scope / 検証範囲 |
|---|---|
| `python3 -B check_paper.py --tables-only` | Python 3.10+ standard library. Checksums, CSV arithmetic, cross-checks and receipt tests. 表と保存記録の検算。 |
| `python3 -B check_paper.py` | Adds standalone decoding of archived account and storage proofs. 統合リポジトリだけで証明を復元し、保存したHelios値と比較。 |
| `python3 -B check_paper.py --checkout-root ..` | Adds pinned proof codec and wallet adapter, 8 packets, 71 allowed and 71 withheld reads, 640 cache decodes. 専門2件を隣に置き実装を接続して追試。 |

For proof checks use Node.js 24 and Python with PyCryptodome (the standalone checker can also use built-in Node Keccak-256). For the full run use Git checkouts with the history specified in the [manifest](../research/replay-20261224.inputs.json). Tested with Python 3.12.16, PyCryptodome 4.8.0, zlib 1.4 and Node 24.24.0. Compression output may vary by zlib version. Check versions before interpreting a mismatch. No installer runs automatically.

実装の追試には上記の環境と、次の2件の履歴を取得できる権限が必要です。浅いクローンでは固定コミットが欠ける場合があります。別途3ファイルを用意した場合は [保存版の配置手順](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee258937a329f34f87f29e61ce2ce929da89c5f7/docs/replay-20261224.md) に従い `--snapshot-root /path/to/files` を指定できます。実行前に3ファイルのGit blob IDを照合します。

- [Ethereum-State-Proof-Compression](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/1cb6ce25dff98c62a6063d8bdec1980d42445b2c)
- [Ethereum-Wallet-Recovery](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/0841760a544758f1f8ec1d6338750068442a485c)

## Claim map / 論文との対応

| Pages | Evidence | Expected result |
|---|---|---|
| 1, 4–7 | [Cache lengths](data/cache.csv) · [Detailed calculations](data/check.py) | At assumed 50% retry on A, 52/64 wins before padding and 2/64 after. B overflows 64/64. |
| 2–3 | [Fixture-specific verifier](proofs/verify.mjs) · [Adapter](../integration/replay_wallet.mjs) | 142 fields from two blocks, 31 balances and 2 slots changed. The adapter receives simulated trust. The 151,120 B comparator is a prior measurement. |
| 8 | [Nine recorded prices](data/w10.csv) | 512 failure sets. Over budget iff at least four retries. |
| 9 | Figure 9, Eq. 10 | Analytical example. Four equally likely inputs give one total and three sequences. |
| 10 | [Paired logs](data/restart.csv) | 88 pairs, rank 44 difference +3.506 ms. |
| 11 | [Synthetic logs](data/million.csv) | 94.72% in address order, 19.03% in trie-key order. |

Run `python3 paper/data/check.py` for the printed tables. The supplement checks recorded measurements. The million-account state is not rebuilt, timings are not remeasured, and Helios is not started. The archived proof checker is separate from the specialist codec. Hashes check consistency within this checkout. They do not establish independent consensus or authorship.

100万口座は合成試験の再集計です。実機の再計測、Heliosの起動、合意層の同期、実運用での秘匿性確認は含みません。640条件は同じ2ブロックを再利用しています。LW-007は未完、LW-009は限定試験です。GPTを利用した内部研究で、外部監査は未実施です。
