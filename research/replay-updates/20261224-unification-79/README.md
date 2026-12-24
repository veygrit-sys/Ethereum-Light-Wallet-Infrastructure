# 隣接分布を保つ期限超過フロー削減　統合受領

吸収する期限超過のフローを、直前値と当段値ごとの周辺分布から生存フローを引いた残差に置き換えた。隣接表の整合性と生存行・列容量により全履歴と同じ生存終端分布を再現する。合成18工程の範囲は両方式[0,1/5]、変数711→579、7反復中央値27.98→10.43 ms。ラベル消去と容量を等式にする誤変異は別々に検出。Lean 16宣言、厳密225構成、SAT 3/1、SMT 31/31。既存復帰実装とネットワークの測定は対象外。 [専門証拠](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/4e74aaae7865425b7161e7e80fcb2bbf8f5cf2c9/research/ex1000/unification-79) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/adaa8c02579cec876a22194fd779e69d19e24818/research/ex1000/unification/79-receipt)

統合回帰はSAT検査28とSMT照合3。保存3入力のblobを照合。LW-007未完、LW-009は限定試験。 [保存基準](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee258937a329f34f87f29e61ce2ce929da89c5f7/docs/replay-20261224.md)
