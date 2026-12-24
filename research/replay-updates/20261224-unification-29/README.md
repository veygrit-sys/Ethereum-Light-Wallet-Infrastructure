# 二費用配分の統合受領

2026-12-24 JST。2件を個別対応。限定412件中231件、残181件（P0由来58、P1由来123）。今回の計136件、条件付き53件・既知の系83件。[今回の全IDと集計](run-summary.json)・[共通側](https://github.com/veygrit-sys/Ethereum-research/tree/960b81e59b1ab25d8c294e163f228b34125749db/research/ex1000/unification/29)・[圧縮側原本](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/8e7c9ae202b5bc23632b976161e8eb8fb6073ca5/research/ex1000/unification-29)・[受領表](receipt.json)。

整数配分の元3点、実数重みの弦境界、Lean3宣言、QF_LRA3件の差分。SATは実数重みの条件のため今回は対象外。基準3入力と原判定、LW-007未完とLW-009限定を維持。次はEX21-016。 `python3 -B check.py COMMON COMPRESSION ORIGINALS PREV_COMMON PROGRESS`。
