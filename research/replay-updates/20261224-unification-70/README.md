# 並列復帰の期限保証　統合受領

EX22-015を固定先行DAGへ拡張した。3工程の反例と、75 DAGにおける参照時刻の集約を再生。新規Lean 7宣言と依存19宣言、12 SAT・12 UNSATのCNF、20 SAT・20 UNSATの有理数SMT、5モデルの上下端を確認した。統合回帰はSAT 28件、SMT 3件。 [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/813e1213f49875c5d352d1339b5cc6b30b0dc28d/research/ex1000/unification/70-receipt)

固定保存版の入力3件のblobは各mainで一致した。LW-007は未完、LW-009は限定試験。今回の性能値は合成DAGのLP比較であり、保存実測・本文の主要値・運用範囲に反映すべき差分は確認されていない。 [保存基準](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee258937a329f34f87f29e61ce2ce929da89c5f7/docs/replay-20261224.md)
