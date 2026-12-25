# PW-A02-01-05　再試行の結果が既存結果と食い違う条件

2026-12-25。[原問](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/803269acec6de3cb04efeb56b3006c9fe7699353/bnb-integration/privacy1500/questions.tsv)の確定部分への追補。[前回の再起動試験](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/8602bb0cf78e0ceaa9937a2f85001a710a2f6ea7/bnb-integration/privacy1500/nym220/verification/20261225-ax2-restart/README.md)では、安定した操作IDに再試行で同じ結果が対応すると仮定していた。今回は異なる結果が来る合成条件を追加。

同じ操作IDの確定行があれば、内容が同じ場合は再試行として扱い、異なる場合は明示的な不一致を返す。いずれも最初に確定した行を保持する。新しいIDだけを登録する。Leanで最初の確定値が任意有限列の再試行で変わらないことと、再試行・不一致の必要十分条件を証明。比較は合成整数値の完全一致。実結果の意味上の同値、エンコード差の処理、安定IDの実装保証は前提外。

`python3 -B check.py` はSQLiteのトランザクションで243列を検査し、初回登録243、同値再試行324、不一致648を分類。ファイルを閉じて開き直した後も別IDを区別し、既存結果の上書きなし。既存の行を保持する `INSERT OR IGNORE` のみでは、同値と不一致を呼出側に区別して返せない対照を確認。`lean Stored.lean` で4命題と公理を再現。実SDK、外部UI、実ネットワーク、速度とSAT・SMTは今回未検証。既知のIDによる再試行制御に関連し、原著同値と新規性は未認定。
