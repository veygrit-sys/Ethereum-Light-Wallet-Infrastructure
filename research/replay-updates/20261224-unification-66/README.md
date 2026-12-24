# 任意工程数の復帰期限上限を受領

2026-12-24 JST。直列 \(n\) 工程、所要時間1〜3、期限 \(n+1\) で、工程別周辺分布を固定した任意依存下の鋭い成功確率上限を受領。上端の達成と3工程への特殊化を形式化。5工程・一様周辺では5/12。2工程だけの切断では2/3となる。[専門原本](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/fcd89e21349aed31444a9a97a248da2dfb3c1125/research/ex1000/unification-66)・[共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/732d3f93ee01b3c392a0fba13553364aa7f87e89/research/ex1000/unification/66-receipt)。

Lean19宣言、厳密有理数格子1,555組、全列挙との照合780組、SAT 12 SAT・45 UNSAT、SMT 6 SAT・6 UNSAT。再取得した12 blobから再生し、統合回帰の別照会28有限・3 SMTも確認。合成16工程3入力で累積和0.143 ms・全列挙1.070 s。測定は上端評価の処理に限る。保存比較版の3入力は同一blobで、LW-007、LW-009の範囲を維持。任意工程数での下端、別期限、本番との対応、外部査読が残る。[受領表](receipt.json)・[回帰ログ](check.log)。
