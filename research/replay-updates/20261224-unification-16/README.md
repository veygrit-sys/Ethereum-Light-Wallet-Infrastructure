# 統一研究16　距離選択と専門側の差分再生

2026-12-24 JST。保存版 ee258937 の3入力を固定コミット・最新mainのblobで照合。今回は差分の検証を実行した。LW-007は未完、LW-009は限定試験。

- EX08-023。等間隔支持でTVとHellingerの順位逆転が起きる条件は、通信長が3種類以上かつ各行の整数質量が4以上。最初の総添字費用は4。原問の平均4 Bと4組を再現。Lean新規31宣言、SAT96、SMT3、厳密算術17,160行対。原問の反証判定を維持。[共通定理](https://github.com/veygrit-sys/Ethereum-research/tree/aa767bc666419e79d39bc6d5a9ab469d05c5dabb/research/ex1000/unification/16)・[専門側](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/e9a808f4ae47f0c8e27545398cdd361a2eabb879/reports/06-20261223/ex1000/unification-16)
- 圧縮。固定2ブロック、8予算、3方式、48フレームと旧表32フレームの再生が一致。64 KiBでの次ブロックは厳密選択152,483 B、追加利得順155,353 B、追加利得率順152,370 B。32 KiBでは圧縮前改善でも圧縮後が増加。197,171セル一致。8予算まとめて同入力で、密な表55.297 msからビット化23.702 ms、tracemalloc 119,915,156 Bから12,730,597 B。新しいブロックは増えていない。[固定実装](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/e48ce6306b22a7db6cae5f029702dce0d6a2baca/research/ex1000/unification-causal-20261224)
- 復帰配分。12,286件の直接列挙、60,060局所照会、250乱数条件と負例を再生。大きな合成入力1件では04の175.678 msから自動選択10.195 ms。追跡ピーク4,280,592 Bから829,552 B。小規模例や自由最適列の流用例では04が速い。実機のウォレット復帰時間や常駐量の測定は対象外。[固定実装](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/03215ba6627fdcc4d9c57a1c14bf7eee90588a27/research/ex1000/unification-causal-20261224)
- EX17-017。独立二率の有限LP、相関と3仮説の合成例、固定語長の3ログ、8枠証人blob、Lean公理7宣言を再生。Leanは独立二法則の極限とマルコフ補助不等式ほか。相関源全体への外挿を保留。[固定証拠](https://github.com/veygrit-sys/Ethereum-research/tree/0ce50792caba27e4c4929316eeed224a51128084/research/ex1000/unification/causal-limit)

bounded は412件中29件に条件付きの一般形・計時・再現への対応があり、383件を積み残す。今回の残数383は、前の対応表に並行研究の4つの一意IDを統合した値。EX08-023は反証済みの別区分。元の1,000判定を更新していない。

## 論文照合

日英v2.0（22ページ）と日英RPC統合v3.0（30ページ）の保存版を確認した。v3.0には8枠反例、独立二率の長期最適性、指定マルコフ源の60%がすでに入っている。今回の距離定理は証明・補題集向け。次回の広い統合論文には、64 KiBでの3方式比較、32 KiBでの圧縮後の悪化、同率を数えた復帰配分の大小両事例を記載できる。主張の単位・分母・固定先は上記。別途進行中の論文改訂と重複するPDFをこの研究からは発行していない。
