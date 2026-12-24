# 抽象木の開示位置と型付き受理条件の統合受領

2026-12-24 JST。20件を個別に対応付けた。限定412件中179件、残233件。条件付き5件、既知の系15件。[共通側の証明と台帳](https://github.com/veygrit-sys/Ethereum-research/tree/f2b99f629c47a3c8c1cef45b3072424c91da46e1/research/ex1000/unification/23)・[圧縮側の原本](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/eb09542a6979764cc2553572bf9da7f2945db6af/research/ex1000/unification-23)・[受領表](receipt.json)。

選択葉の兄弟位置の重複除去と、経路上の既知位置も除いた追加開示の個数を分けた。幅64・選択24の同一の占有分布を返す2実装で、係数DPの中央値36.738 ms、包除0.148 ms。合成入力における個数計算。Lean9宣言の公理と変異2件、SAT4・SMT4を検査。元判定と基準保存版の入力を維持。LW-007未完、LW-009限定。

`python3 -B check.py COMMON COMPRESSION ORIGINALS PREV_COMMON PROGRESS`。次の着手候補はEX15-001。
