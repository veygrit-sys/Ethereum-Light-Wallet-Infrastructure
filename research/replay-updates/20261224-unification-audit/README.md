# EX1000の原問対応監査と追加受領

2026-12-24 JST。限定412件すべての対応を監査。今回照合した19件は第48・49回で受領済み。共通の第50回・第51回は既受領IDに対する追加定理と独立再現で、原問の件数や状態を動かさない。元の台帳397 proved・412 bounded・191 refuted。重点17件は16条件付き一般形と計時1件、200モデルの5役割を1,000原問に照合。[共通監査](https://github.com/veygrit-sys/Ethereum-research/tree/1bb1fcc0802a1eb14ae598b74007208e4a8b8771/research/ex1000/unification/coverage-audit-20261224)。

- EX33-002では、独立Bernoulli尾事象の重要度サンプリングで最適な提案率を決める単調残差をLeanで確認し、元入力の根を有理数区間で包囲した。二次モーメントから残差への導出は手証明。固定三次式をSMTで2件、厳密有理数で1,771形状。[第50回](https://github.com/veygrit-sys/Ethereum-research/tree/94fdb00dafe6130f691d0bf12a17f45c272d94cb/research/ex1000/unification/50)。
- EX39-015では、一定の閾値と遅延、流入なしの整数モデルについて、任意初期履歴で終値と到達時刻を形式化。Lean15宣言、合成53,144履歴、元150履歴は再生。固定合成入力の端点計時は0.878924 msから0.003064 ms、Python割当ピーク2040 Bから224 B。合成入力の単一端点の比較。[第51回](https://github.com/veygrit-sys/Ethereum-research/tree/dedd8d290a06b18248acc751b6a2fedd7be4db26/research/ex1000/unification/51)。

保存比較版 ee258937a329f34f87f29e61ce2ce929da89c5f7 の3入力は最新側とのblob一致を確認。圧縮・復帰・プライバシーの取り込み対象に変更された保存再生入力は確認されなかった。LW-007は未完、LW-009は限定。本研究の数理結果・検算器と本番観測の対応は未確認。論文の主要な実測・適用範囲を変更する証拠は今回なし。

[受領表](receipt.json)・[独立回帰ログ](check.log)・[固定環境のゲート結果](gate.json)。固定版をそれぞれ用意し、`python3 -B check.py COMMON50 COMMON51 COVERAGE_AUDIT PROGRESS_TSV COVERAGE49_TSV`。各共通記録の検算やLeanは元の記録の手順で再実行できる。
