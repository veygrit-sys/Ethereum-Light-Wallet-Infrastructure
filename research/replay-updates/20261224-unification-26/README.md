# 多状態の長さ・公開停止・遷移係数の統合受領

2026-12-24 JST。10件の個別対応。限定412件中213件、残199件。今回の統一研究19〜26で118件。[共通側](https://github.com/veygrit-sys/Ethereum-research/tree/bbab8867a1d1a80a12870ae3f1519364d3d164f9/research/ex1000/unification/26)・[観測側原本](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/8f79cc78b80c5fab182218ed295bb46a783a0642/reports/06-20261223/ex1000/unification-26)・[受領表](receipt.json)。

元の3状態で均等非対角7/16、自由配分5/8。自由配分を4状態へ広げると行間TVの最大1を達成できる。これは人工の一段遷移の上限。Brierの加重有限和、共通条件付き分布と停止ラベルのTV、各費用を独立検算。Lean11宣言、SAT4、SMT10。前向き合算の16枠試験で中央値124.737 msから15.924 ms、追跡ピーク2,792,488 Bから4,210,792 B。

基準の3入力、原判定、LW-007未完とLW-009限定を維持。並行して保存された[独立論文v3.4](https://github.com/veygrit-sys/Ethereum-research/tree/cc9e7c8442074555a1ce32749710738046969e57/research/ex1000/unification/rpc-v34)を確認。この回は合成条件の照合で本文の結論や主要実測を更新する差分は発生していない。次はEX19-001。

`python3 -B check.py COMMON PRIVACY ORIGINALS PREV_COMMON PROGRESS`。
