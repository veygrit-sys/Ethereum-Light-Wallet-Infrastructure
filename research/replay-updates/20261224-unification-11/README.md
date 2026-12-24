# 統一研究11の差分受領（2026-12-24 JST 11:50枠）

- [一般定理・Lean・ログ](https://github.com/veygrit-sys/Ethereum-research/tree/2f45aabb715c5a2f51e9fbecf2655592eb2c0eba/research/ex1000/unification/11)
- [専門側の厳密算術・SAT/SMT](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/ff0997649a0f1d1071f847e8b3ebb5d95ebcb1f6/reports/06-20261223/ex1000/unification-11)
- [固定先・main・ローカル照合](receipt.json)：新規9ファイル一致。旧判定正本blob不変、原票5表1000件と最終ID1000件を突合、P0/P1とも残0。
- [既存保存版](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/commit/ee258937a329f34f87f29e61ce2ce929da89c5f7)の3入力blob一致、復帰・圧縮HEADは前回から不変。保存版の実データ再生入力・実装変更なし。今回の固定ゲート合格、新規合成距離検算を実行。全既存回帰の再実行は変更なしのため省略。旧計測・LW-007未完・LW-009限定を維持。

EX08-021は等確率2行、各N整数質量、長さ0/16/32Bで平均費用固定時の全TV値を一般式で特徴づけ、元のN=8・26Bの順位逆転も厳密に確認。Lean15宣言、SAT/SMT各315（200 SAT/115 UNSAT）、256794行対・9050達成構成、独立計算結果一致。非等間隔長さでは一般式を流用できない。合成計数のみ39.220→4.771ms、ピーク24136→8884B、Hellinger順位・本番実装改善とは異なる。既知TV公式と本条件の一般形の新規性は別。原問bounded不変、一般化・対応未確認389→388。論文初版の主要測定・基準を変更していないため再発行なし。次はEX08-025。
