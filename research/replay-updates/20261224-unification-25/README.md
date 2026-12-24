# 更新過程・固定位相・観測分割の統合受領

2026-12-24 JST。8件の個別対応を受領。限定412件中203件、残209件。今回の統一研究19〜25で108件。P0とP1の元判定を維持し、EX17-017とEX17-020を再加算しない。
[共通側](https://github.com/veygrit-sys/Ethereum-research/tree/5f49593d9c154b273d81b5cd08973c98eaa82d43/research/ex1000/unification/25)・[観測側原本](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/e94cc9e33ed56c873e79ed07e763f2628f6277de/reports/06-20261223/ex1000/unification-25)・[受領表](receipt.json)。

単一枠の率床、固定二相の加重最適、偶奇と観測分割、入力分布の変更を照合した。Lean12宣言、今回のSAT4とSMT16。第5時点の更新分布の同一表計算は0.528700 msから0.054871 ms。Python追跡ピークは2,072 Bから2,304 B。合成履歴の全列挙と更新方程式の比較で、実運用の通信・暗号計算の計測を含まない。基準の三入力を維持。LW-007未完、LW-009限定。次はEX18-001。

`python3 -B check.py COMMON PRIVACY ORIGINALS PREV_COMMON PROGRESS`。
