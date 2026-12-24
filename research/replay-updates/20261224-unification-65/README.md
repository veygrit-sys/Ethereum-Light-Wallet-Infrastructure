# 三工程の期限成功率　工程別周辺分布

2026-12-24 JST。直列3工程、所要時間1〜3、期限4。工程ごとの固定周辺分布だけが既知の場合に、成功確率の鋭い区間を確定した。任意依存下の両端と全中間値の達成、原問の独立一様成功率4/27を形式化。周辺分布が異なる正例の範囲は13/24〜5/6。[専門側の原本](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/516a1e7c9c539bdd82885af98077eddc163590b2/research/ex1000/unification-65)・[共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/267f2d302bb9efa0409305f916e786d8e91d23fc/research/ex1000/unification/65-receipt)。

保存した14 blobを取り直して検算した。Lean 21宣言で標準公理のみ。厳密算術4,618組、別表現のSAT 7 SAT・6 UNSAT、SMT 12 SAT・12 UNSAT。統合回帰で別の有限28照会とSMT3照会を確認。合成60入力で閉形式と汎用LPの両端が一致。保存版の比較入力3件は同一blob。既存の実測試料、LW-007の未完、LW-009の限定範囲を維持した。

限定412件の個別対応は完了済み。今回の追加は既存のEX22-015の深化。条件を外した一般化、実装適用と外部査読は継続課題。現行の軽量ウォレット統合論文2.0の主要な結論・実測値・実装範囲は維持。[照合表](receipt.json)・[回帰ログ](check.log)。
