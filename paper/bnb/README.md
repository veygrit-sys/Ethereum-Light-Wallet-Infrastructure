# BNB payment evidence · 決済予算の一括判定

[日本語論文](BNB_Payment_Evidence_JA.pdf) · [English paper](BNB_Payment_Evidence_EN.pdf) · [全計測値](trials.csv) · [集計表](summary.csv) · [追加実験と継続目標](../../bnb-integration/grants-bg200/grant200/verify78/allfit/)

2026-12-25 · Research supplement 05 · Private research draft. This is a separate application study. It does not change the Ethereum light-wallet paper, its 11-page evidence map, or any claims about wallet communication. Both papers cover local measurements. No claims about actual service throughput, network finality or external audit.

## 第5版の追加検証 / Full output and ordered read-ahead

[実装と測定手順](../../bnb-integration/grants-bg200/grant200/verify78/twenty/pipeline/steady/) · [最終試験](../../bnb-integration/grants-bg200/grant200/verify78/twenty/pipeline/steady/confirm/panel.csv) · [全方式の判定](../../bnb-integration/grants-bg200/grant200/verify78/twenty/pipeline/steady/audit.csv)

日英各20ページ。16〜18ページにメモリ削減、IDの書式、検証範囲を、19〜20ページに全14条件の最終試験と先読み版の再現性を追加した。全14条件の最終試験Eで、同一のaheadが両回で中央値20倍以上となったのは14条件、安定20倍は2条件、ピークRSS90%以上削減は14条件、両基準の合格は2条件。RSS削減率は91.17〜93.47%。

The five studies retained 4,416 complete outputs. In the final 14-workload panel, 2 met the paired speed gate and 14 met the peak RSS gate in both rounds. The 65 Lean results cover separate models with explicit assumptions. They do not certify the full concurrent executable. Rust was unavailable and has no timing result.

## 第4版の検証 / Parallel output and mixed identifiers

[追加実装と実測条件](../../bnb-integration/grants-bg200/grant200/verify78/twenty/pipeline/) · [判定表](../../bnb-integration/grants-bg200/grant200/verify78/twenty/pipeline/audit.csv) · [39定理](../../bnb-integration/grants-bg200/grant200/verify78/twenty/pipeline/formal/)

第4版は日英各15ページ。13〜15ページにファイル出力の並行化、バッファーの受け渡し、任意IDと数値IDを併用する場合の検証を追加した。主試験の10条件で最大RSSは半減、安定20倍は4条件。追試の大整数・変動額・拒否混在は引き続き未達。Rustは未測定。旧版の結果はそのまま残した。

The fourth supplement adds 1,872 file observations, including a separately labelled UTF-8 pilot and two balanced follow-ups. The offline audit recomputes the new tables and checks the 39 theorem dependency records. Timing is specific to the adapter and the host. The C++ numeric-only results do not establish a Rust speed ratio.

## 第3版の検証 / Mixed-policy review

[実装と再現手順](../../bnb-integration/grants-bg200/grant200/verify78/twenty/) · [条件ごとの安定性](../../bnb-integration/grants-bg200/grant200/verify78/twenty/audit.csv) · [形式証明](../../bnb-integration/grants-bg200/grant200/verify78/twenty/formal/) · [ID末尾の追加試験](../../bnb-integration/grants-bg200/grant200/verify78/twenty/accelerated/)

8〜12ページで非連番ID、複数受取先、大整数、保留混在に拡張。10万件のファイル入出力では全10条件で最大RSSを半減。速度は全件受理の基本・大整数で2回とも中央値20倍を超えたが、両回で各11組以上という安定基準は全10条件で未達。メモリ上の試験とID索引の追加試験を別集計した。12ページにID索引を使ったファイル試験を追加した。中央値が両回で20倍以上だったのは6条件中3条件で、安定基準は全6条件で未達。Rustの実測は保留。

The 12-page third supplement preserves the seven historical pages. The paper checker reaggregates the new observations with the standard Python library. The full SDK, Lean and native checks have separate prerequisites in the linked directory. Speedups refer to a specific adapter, JSON representation, runtime and measurement interval.

## 第2版の追加結果 / Full-output follow-up

[12項目の実装と全測定](../../bnb-integration/grants-bg200/grant200/verify78/tenfold/) · [自然数上の同値性](../../bnb-integration/grants-bg200/grant200/verify78/tenfold/formal/) · [JSON比較](../../bnb-integration/grants-bg200/grant200/verify78/tenfold/native-results.csv) · [JSON追試](../../bnb-integration/grants-bg200/grant200/verify78/tenfold/native-repeat-results.csv) · [バイナリ追試](../../bnb-integration/grants-bg200/grant200/verify78/tenfold/packed-native/repeat-results.csv)

日英各7ページ。4〜7ページに10万件の固定額・変動額を追加。通常のJSON＋既存SDKの予約処理に対し、専用C++版は初回18.66倍・18.31倍、追試17.76倍・19.17倍。同じ高速処理に予約を加えた対照との比は2.28〜2.79倍。全体の10倍を一般化しない。

Run the tenfold/check.sh script from the linked experiment for local replay. The paper checker also reaggregates the two JSON trials, binary trials, buffer reuse and component samples, and checks archived arithmetic evidence. Theorem checking requires the pinned tools separately. The first three pages preserve the original study.

## 第1版の結論

同じ10万件でも、固定額と変動額のいずれも全件受理なら既存SDKが速く、後半の半数を拒否する場合は自作の最適化版が速かった。1件の上限を97に固定し、2種類の金額と2種類の受理条件を組み合わせた。各条件12組で同じ順位を確認した。前回の2条件比較とは別の測定であり、異なる実行間の中央値を混ぜない。ここでの最適化版は verify78/performance/optimized.mjs。後続の全件受理の改良版は上記の追加実験に記録した。

## Recheck the archived measurements

From paper/bnb, run `python3 -B check.py`. Standard library only. The script checks the input hashes in pins.json, method order, sample counts, comparator verdict digests from the prior run, peak RSS, medians, observed nearest-rank p95 and paired wins. It recomputes summary.csv from 144 prior observations plus 144 new observations. It also checks the classification totals of the 80 local acceptance rows. All 100,000 verdicts in each measured crossed run were checked against the expected prefix during measurement. The CSV preserves each mismatch count. Timing values are environment specific.

## Repeat or extend

Start in a disposable copy of the private branch, using Node 24.24.0, Python 3.12, Linux x64. Set BNB_BUDGET_SOURCE to the absolute directory containing the two [pinned SDK files](https://github.com/bnb-chain/bnbagent-sdk/tree/9ccb752beeaabe699810aac748e028dac965d247/typescript/src/x402) budget.ts and errors.ts. The original sample driver checks the two Git blob IDs before import. Preserve trials.csv outside the working copy or rename it in the copy, then run `python3 -B measure.py` and `python3 -B check.py --print`. A refusal to overwrite trials.csv is intentional. To regenerate the historical PDFs, use the recorded files and `python3 -B make.py` with reportlab, fontTools, Noto Sans CJK and Liberation Sans. The figures describe only the archived measurements. Review the prose separately when refreshing data.

The SDK benchmark uses a single numeric address shim. A transaction signature, RPC, a live chain and real funds are outside the experiment. The observed rank reversal does not identify the break-even rejection rate. Funding review should keep the two workloads separate and refer to the [subsequent full and compact review trials](../../bnb-integration/grants-bg200/grant200/verify78/allfit/).
