# BNB payment evidence · 決済予算の一括判定

[日本語論文](BNB_Payment_Evidence_JA.pdf) · [English paper](BNB_Payment_Evidence_EN.pdf) · [全計測値](trials.csv) · [集計表](summary.csv) · [追加実験と継続目標](../../bnb-integration/grants-bg200/grant200/verify78/allfit/)

2026-12-25 · Research supplement 01 · Private research draft. This is a separate application study. It does not change the Ethereum light-wallet paper, its 11-page evidence map, or any claims about wallet communication. Both papers cover local measurements. No claims about actual service throughput, network finality or external audit.

## 今回の結論

同じ10万件でも、固定額と変動額のいずれも全件受理なら既存SDKが速く、後半の半数を拒否する場合は自作の最適化版が速かった。1件の上限を97に固定し、2種類の金額と2種類の受理条件を組み合わせた。各条件12組で同じ順位を確認した。前回の2条件比較とは別の測定であり、異なる実行間の中央値を混ぜない。ここでの最適化版は verify78/performance/optimized.mjs。後続の全件受理の改良版は上記の追加実験に記録した。

## Recheck the archived measurements

From paper/bnb, run `python3 -B check.py`. Standard library only. The script checks the input hashes in pins.json, method order, sample counts, comparator verdict digests from the prior run, peak RSS, medians, observed nearest-rank p95 and paired wins. It recomputes summary.csv from 144 prior observations plus 144 new observations. It also checks the classification totals of the 80 local acceptance rows. All 100,000 verdicts in each measured crossed run were checked against the expected prefix during measurement. The CSV preserves each mismatch count. Timing values are environment specific.

## Repeat or extend

Start in a disposable copy of the private branch, using Node 24.24.0, Python 3.12, Linux x64. Set BNB_BUDGET_SOURCE to the absolute directory containing the two [pinned SDK files](https://github.com/bnb-chain/bnbagent-sdk/tree/9ccb752beeaabe699810aac748e028dac965d247/typescript/src/x402) budget.ts and errors.ts. The original sample driver checks the two Git blob IDs before import. Preserve trials.csv outside the working copy or rename it in the copy, then run `python3 -B measure.py` and `python3 -B check.py --print`. A refusal to overwrite trials.csv is intentional. To regenerate the historical PDFs, use the recorded files and `python3 -B make.py` with reportlab, fontTools, Noto Sans CJK and Liberation Sans. The figures describe only the archived measurements. Review the prose separately when refreshing data.

The SDK benchmark uses a single numeric address shim. A transaction signature, RPC, a live chain and real funds are outside the experiment. The observed rank reversal does not identify the break-even rejection rate. Funding review should keep the two workloads separate and refer to the [subsequent full and compact review trials](../../bnb-integration/grants-bg200/grant200/verify78/allfit/).
