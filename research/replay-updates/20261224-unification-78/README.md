# 隣接工程時間の分布を保存する復帰フロー　統合受領

有限DAGで隣接する工程時間の同時分布を固定した場合、履歴分布と状態遷移フローの間で、全隣接周辺分布および終端状態の分布を両方向に保存する。公平な二値3工程の締切ゼロ達成率は0〜1/4、全工程独立なら1/8。元の独立分布の原問は別に維持。9工程の同一人工入力は19,683変数と306変数で同じ区間[0, 5/12]を再現した。実装の本番速度比較は対象外。固定範囲のLean 11宣言、厳密有理数225照合、SAT 3/5、SMT 16/16、統合回帰28 SAT・3 SMT。 [専門証拠](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/22ed9c49db8345b59139cdeccac403378af49438/research/ex1000/unification-78) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/0dc2de85c9fdec2d28947ef7213fb7ad9f9614a9/research/ex1000/unification/78-receipt)

統合回帰はSAT検査28とSMT照合3。保存3入力のblobを照合。LW-007未完、LW-009は限定試験。 [保存基準](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee258937a329f34f87f29e61ce2ce929da89c5f7/docs/replay-20261224.md)
