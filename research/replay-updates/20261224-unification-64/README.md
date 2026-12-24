# 公開回数と全観測の相互再現を受領

2026-12-24 JST。回数の分布から、同じ一つの確率核で二候補の順序付き観測の分布を復元できる必要十分条件を確認した。独立二値列で枠別のオッズ倍率が共通なら、両観測は分布の比較に同じ情報を持つ。各条件での形式証明と負例を再生。5追加Lean宣言、30合成モデル、630入力確率、SMT各1 SAT・1 UNSAT。[共通原本](https://github.com/veygrit-sys/Ethereum-research/tree/8b31c2df46ae60db6b0f8c5f6f38d97363270a45/research/ex1000/unification/64-recovery)。

[56〜63のまとめ](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/tree/c08ee4206b607e2c25323b055fa83c44535718ca/research/replay-updates/20261224-unification-63) と合わせ、今回の追加は159 Lean宣言、CNF 7照会とSMT 27照会。元の1,000問、200モデル、限定412件は同じ台帳。照合した比較保存版の圧縮、復帰、観測の3入力も維持。LW-007未完、LW-009限定。各モデル間の一般的な相互含意、実運用への適用、学術的新規性と外部査読は残る。合成検証に基づく実測表の差し替えや論文再発行は行っていない。[照合表](receipt.json)・[確認ログ](check.log)。

EX17-017の既存の逆変換と決定的公開ラベル条件（q≤1/2）を固定版から再実行した。Lean 56宣言の公理監査と有理数の結果が保存版と一致した。この再生は追加宣言数に含めていない。 [既存の逆変換・証明](https://github.com/veygrit-sys/Ethereum-research/tree/8b31c2df46ae60db6b0f8c5f6f38d97363270a45/research/ex1000/unification/causal-20261224/inverse)。
