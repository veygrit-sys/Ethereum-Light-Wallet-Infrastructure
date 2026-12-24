# 統一研究10 — EX22-011の対応確認

2026-12-24 JST、10:50枠。[09受領](../20261224-unification-09/)の後、[共通10](https://github.com/veygrit-sys/Ethereum-research/tree/d7a1d97b3d10aa541be3cc1d12c31d626c7415bb/research/ex1000/unification/10)・[復帰側原本](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/3a79fb6ec69c6ddf12f4e36fa268d47c75e2ac25/research/ex1000/unification-10)の6ファイルの固定・main・ローカルblob一致。[監査](receipt.json)。

任意有限同時分布で順序依存待ちのない平均期限は、全順序が同じ平均値となるため全許容または全不許容。原条件6>4、0/6順序。独立性は不要。相関を変えると同じ平均でも成功率は4/27、1/3、0と異なる。7宣言のLean公理監査、96有限同時分布・13,968順序、SAT/SMT各10件（6 SAT/4 UNSAT）。合成7作業の直接列挙94.434msと平均和0.0983ms、割当ピーク双方1800B。既知の線形性の原ID対応確認で新規性・本番性能改善ではない。

復帰側09から合成検算3ファイル追加のみ、保存版の復帰入力wallet/recovery.mjs不変、他2リポHEAD不変。旧回帰成功版を保持。EX原票397/412/191・P0/P1残0、一般化・対応未完389件。今枠の新規検証計82Lean宣言、SAT140（75 SAT/65 UNSAT）、SMT50（22 SAT/28 UNSAT）、03/05再生及び共通ゲート別。LW-007未完、LW-009限定、初版の実測値を置換しないため論文再発行なし。次は同モデルの未確認結論、別原IDから選定する。実装全体・外部査読・新規性は未完。
