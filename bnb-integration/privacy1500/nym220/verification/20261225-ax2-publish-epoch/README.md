# PW-A02-01-05 · 停止と再開の間で結果を確定する条件

2026-12-25 JST。[元の設問](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/990752a706703d507349f2088c9a6919efaea429/bnb-integration/privacy1500/questions.tsv) は、経路が停止したときの送信試行、直通への切替、誤った成功を区別するもの。[前回の測定](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/tree/3b88e26046e643030f853c9a119eca5a4bda74e5/bnb-integration/privacy1500/nym220/verification/20261225-ax2-batch) は送信と応答の境界。今回はSDKが模擬応答を返した後、UIが結果を確定する前の順序を調べた。

固定SDKは bnb-integration/sdk.ts、Git blob c2aee63ddc464de78a5e39174786fc9477da7b46。既存の createReader に模擬応答を注入し、4設定×3操作で、停止→再開の順序を保つ確定位置3種を作った。停止前の確定は両方式12/12。停止中は両方式0/12。停止後に再開してからの旧結果の確定は、開状態の確認だけでは12/12、受付世代と開状態の照合では0/12。再開後に新規受付した対照は両方式12/12。実通信もSDKの改変もなし。この試験で新たに数えた誤りは表示の確定であり、後続送信・経路そのものを測っていない。

条件は、再開ごとに世代が単調増加し、すべての表示が同じ窓を通り、受理確認と表示が一つの同期区間にあること。受付世代が現世代に等しい開状態なら受理でき、古い場合は再開後も拒否する。開状態だけに射影すると、同じ開状態で現世代の結果と旧世代の結果を区別できず、逆向きの判定は復元できない。線形化可能性の順序モデルは [Herlihy–Wing 1990 §2](https://www.cs.columbia.edu/~wing/publications/HerlihyWing90.pdf) を参照。ここでは小さな同期モデルを仮定し、分散UIや実SDKの線形化可能性全体を証明していない。

- `node check.mjs /path/to/bnb-integration/sdk.ts`。固定blobを照合してから実行。合成36条件を各方式で比較。
- `env -u LEAN_PATH lean Commit.lean`。4宣言をLean・Stdで検査し公理を記録。 `python3 -B solvers.py --cadical /path/to/cadical --z3-library /path/to/libz3.so.4`。旧結果の確定が両論理で対照はSAT、世代付きはUNSAT。現世代の対照はSAT。時間・メモリ計測なし。固定環境は environment.json 欠落のため共通ゲート未通過。
- 知識ベースの近傍PW-A02-01-06は、応答順を変えた照会の帰属を問う。本試験のSDK完了後の世代付き表示規則を同値としない。OS側経路、プロセス再起動と永続世代、通信の停止は未検証。
