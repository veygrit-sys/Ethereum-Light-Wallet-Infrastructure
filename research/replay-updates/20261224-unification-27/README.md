# 較正設計・評価分割・巡回配置の統合受領

2026-12-24 JST。8件の個別対応。限定412件中221件、残191件。今回の統一研究19〜27で126件。[共通側](https://github.com/veygrit-sys/Ethereum-research/tree/4b2e54e93d1e846b090aa03f85771e6e2be73193/research/ex1000/unification/27)・[観測側原本](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/608b555d4b046ed73f1f4bd7315f534818baa387/reports/06-20261223/ex1000/unification-27)・[受領表](receipt.json)。

n巡回枠、幅wの各窓、任意t点消失後に1点以上なら最小点は ceil(n(t+1)/w)。窓の個数による下界と周期的な床差による達成を確認。元の6枠では最小4点。220設定の全列挙、新規SAT6・SMT8、Lean11宣言。原入力で最小配置数を返す全数探索と直接構成は中央値0.047250 ms対0.001562 ms。合成較正、分割、停止についても条件付きの対応を固定。

基準の3入力と旧指標を維持。LW-007未完、LW-009限定。次はEX20-001。 `python3 -B check.py COMMON PRIVACY ORIGINALS PREV_COMMON PROGRESS`。
