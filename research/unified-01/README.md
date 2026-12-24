# Two-ceiling implementation cross-check · 2026-12-24

[Theory and model register](https://github.com/veygrit-sys/Ethereum-research/tree/f36fa84a2b778697ac5213c431f294996eeef684/research/ex1000/unification) · [Paper](../../paper/)

Run `python3 research/unified-01/compare.py` at the root. The existing sorted split implementation and an exhaustive scan of distinct smaller ceilings agree on both ceilings and the total for ten groups of 64. Output columns are design, width, target, ceilings, total bytes, oracle µs and existing implementation µs. Median of seven batches of 100 calls per group. Sorting is included, file access excluded. Groups are fitted separately as a regression check only. The paper fits on circular A at width 32 and freezes the ceilings for transfer. No change to the fitting policy or claims. Single observed length, no network or privacy guarantee.

全640条件を10群に分け、各群で再最適化して独立計算と照合した。全列挙と既存処理の比較であり、変更前後の高速化測定ではない。上限への片側丸めと両側誤差の最小化は異なる。EXの件数、論文の採否、LW-007とLW-009の状態は変更していない。
