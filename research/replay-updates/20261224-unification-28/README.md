# 依存関係の閉包・連続休止・期限の統合受領

2026-12-24 JST。8件の個別対応。限定412件中229件、残183件。統一研究19〜28で134件。元判定の397 proved・412 bounded・191 refutedを保持した。[共通側](https://github.com/veygrit-sys/Ethereum-research/tree/3c842f76b6e6887c41cdaa1315eb3ee1e0c69ab1/research/ex1000/unification/28)・[観測側原本](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/32074d9d20d5fd3cb4762137a73309e8154d0288/reports/06-20261223/ex1000/unification-28)・[受領表](receipt.json)。
 [今回の集計](run-summary.json)。
最小実行集合の下方閉包、連続休止の空区間ごとの最小数、期限の接頭辞容量を照合。Lean7宣言、新規SAT4・SMT4。DAG1098設定、連続休止4096設定、期限・容量31,062設定で独立計算と一致。16仕事で最小合法実行集合を返す全数探索の中央値3.331 ms、閉包計算0.000711 ms。合成の計算比較。

基準3入力を維持。LW-007未完、LW-009限定。次はEX21-006。 `python3 -B check.py COMMON PRIVACY ORIGINALS PREV_COMMON PROGRESS`。
