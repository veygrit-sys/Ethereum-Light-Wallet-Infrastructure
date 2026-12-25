# PW-A02-01-05　書込ロックと操作IDの再照合

2026-12-25。[原票](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/388d9273675222d7fc523feb003808286b55efa3/bnb-integration/privacy1500/questions.tsv)と[不一致時に最初の確定値を維持する追補](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee9a3fccd2319793d9d325b4dcd5954185299850/bnb-integration/privacy1500/nym220/verification/20261225-ax2-result-conflict/README.md)を基準に、別接続で書き込むときの境界をローカルSQLiteで調べた。

2接続が同じ合成の結果台帳を書き込む。先行接続が BEGIN IMMEDIATE のあと未確定行を持つ間、別接続の BEGIN IMMEDIATE はタイムアウト0で SQLITE_BUSY を返す。先行接続がロックを解放してから取り直し、確定行をIDと値で照合する。相手のコミットなら同値再試行か不一致を区別し、ロールバックなら行は存在せず再試行で登録できる。ロックが解放されるまでの待ち時間や、呼出順の公平性は前提に含めない。

合成値3×3、同・別キー、コミットとロールバック、DELETEとWALの72構成。ロック保持中は72件でBUSY。解放後は登録54、同値再試行6、不一致12で、確定行の内容を両接続から照合。 `python3 -B check.py` と SQLite 3.55.0 で再現する。別接続を使う手順依存の機能試験。外部の並列スケジューラ、実SDK、実ネットワーク、ストレージ障害、速度・メモリは未検証。Leanの先行状態遷移は[前回](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee9a3fccd2319793d9d325b4dcd5954185299850/bnb-integration/privacy1500/nym220/verification/20261225-ax2-result-conflict/Stored.lean)を参照。この追補で新規Lean・SAT・SMTは実行していない。旧判定への加算なし。
