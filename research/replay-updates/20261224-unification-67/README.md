# 任意工程数の復帰期限成功率の達成区間

2026-12-24 JST。所要時間1〜3の直列 \(n\) 工程、期限 \(n+1\)、工程別の周辺固定・任意依存のもとで、成功率の上端、下端、全中間値の達成を受領した。4工程の例では3/10〜9/10。3工程の既存結果に戻る条件も形式化。[専門原本](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/861fbb24ffdb74b5fe0e3561a249be8611fed205/research/ex1000/unification-67)・[共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/55680440427c489d61358a84f64c91d058dbde9c/research/ex1000/unification/67-receipt)。

追加Lean23宣言、上端の既存19宣言、厳密算術1,555組、SMT 14 SAT・7 UNSATを固定blobで再生。CNFは前回の固定結果を再利用。別の統合回帰28有限照会とSMT3照会も成功。6工程の合成12入力では下端の式で0.141 ms、汎用LPで51.06 ms。プロセスのピークRSSは13.1 MiBと62.5 MiB。実装の復帰性能の測定は含まない。

二項事象個数部分はRüger境界と照合。三値全体の学術的新規性は保留。保存版の3入力と原問台帳を維持し、LW-007は未完、LW-009は限定。既刊論文2.0は維持。[受領表](receipt.json)・[回帰ログ](check.log)。
