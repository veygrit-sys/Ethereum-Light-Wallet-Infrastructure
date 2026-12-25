# PW-A02-01-05　停止・再開をまたぐ表示の二重確定

2026-12-25 JST。[原票](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/180d8d5612ed80f45912feb3c11d762f04f843b1/bnb-integration/privacy1500/questions.tsv)の誤成功に関する補足。原問の停止位置別の送信試行と直通切替は先行試験の範囲で、今回は表示確定を扱う。[先行の受付世代試験](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/180d8d5612ed80f45912feb3c11d762f04f843b1/bnb-integration/privacy1500/nym220/verification/20261225-ax2-publish-epoch/README.md)。

同一プロセス内で、受付時の世代が現在と一致し、受付中であり、同じ論理操作IDを未表示のときだけ結果を確定し、台帳に記録する。キーは再試行・再開を通して安定し、台帳は再開時も保持する。照合・記録・確定の間に割込みがないことを仮定する。

| 方式 | 二重確定を生じた条件 |
| --- | ---: |
| 受付世代のみ | 48 / 60 |
| 操作IDを記録し再開時に消去 | 12 / 60 |
| 操作IDを再開後も保持 | 0 / 60 |

4設定、3操作、5順序を注入トランスポートで比較。別IDの表示と閉状態での拒否を確認。再開前に表示済みの操作を同じIDで再試行する条件では消去版が再表示した。Leanの4宣言は台帳の単調性、一意性の保存、再受理時と旧世代受理時の状態不変を証明し、公理は propext と Quot.sound。CaDiCaL と Z3 の限定検査は二回分の受理に対し台帳保持を UNSAT、保持情報の脱落を SAT とした。

同じ12,000イベントで7回測定した台帳処理の中央値は線形探索257.296 ms、集合0.557 ms。別計測したPython追跡ピークは154,088 Bと697,448 B。SDK全体の処理時間、プロセス間の共有、クラッシュ復旧、実通信は未検証。

既知性は関連。[Birrell・Nelson 1984 §3.2](https://pages.cs.wisc.edu/~remzi/Classes/736/Papers/birrell-rpc.pdf#page=7)は呼出識別子によるサーバ側の重複抑止を扱う。ここでは同一プロセスの表示確定を扱い、命題間の双方向写像は未確認。

再現は `node check.mjs /path/to/bnb-integration/sdk.ts`、`python3 bench.py`、`python3 solvers.py --cadical /path/to/cadical --z3-library /path/to/libz3.so.4`、`lean Seen.lean`。SDKのblobを照合してから模擬応答を注入する。共通固定ゲートは環境記述の欠落で保留。
