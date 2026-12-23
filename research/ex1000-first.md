# EX1000 初回還元 — EX03-001/002

[共通台帳](https://github.com/veygrit-sys/Ethereum-research/blob/c19f3431a71bb3ff61661536ae3965e132ef06e1/research/ex1000/README.md) · [限定モデルの証明](https://github.com/veygrit-sys/Ethereum-research/blob/c19f3431a71bb3ff61661536ae3965e132ef06e1/research/ex1000/first_privacy.md) · [厳密有理数検算](https://github.com/veygrit-sys/Ethereum-research/blob/c19f3431a71bb3ff61661536ae3965e132ef06e1/research/ex1000/first_privacy.json) · [再現コード](https://github.com/veygrit-sys/Ethereum-research/blob/c19f3431a71bb3ff61661536ae3965e132ef06e1/research/ex1000/first_privacy.py)

一枠、必須32B、実要求事前確率0<p<1、ダミー32Bの確率q、観測は長さ0/32Bのみに限定。条件付きTV=1-q。許容TV εに対し最小期待量は32[p+(1-p)(1-ε)]。1,356条件で有理数全列挙一致。2課題に共通の1証拠であり、新規性・Leanコンパイル・実通信の安全性・独立外部査読は未確認。無補完と完全補完の端点を既存成果と重複計上しない。

LW-003（長さ観測による識別）を精緻化する候補。同じ限定モデルのεによる費用下限を追加したが、実装の通信サイズ・時刻・再送との同値は未検証。統合側での再現には固定入力と検証器が必要。専門側の成果と共通台帳を正本として保持する。
