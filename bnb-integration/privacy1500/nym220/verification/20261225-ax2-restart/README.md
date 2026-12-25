# PW-A02-01-05　プロセス再起動と結果の永続化

2026-12-25。[原票](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/4e8492a24fff2f3565fdccf3f1cecc5273e89b2c/bnb-integration/privacy1500/questions.tsv)に対する表示確定の派生検証。[同一プロセス内で安定IDを保持する先行試験](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/74d639e16744f9942a3bce2344cd3c17050118f3/bnb-integration/privacy1500/nym220/verification/20261225-ax2-publish-once/README.md)に、揮発状態を失う再開を追加した。IDは論理操作ごとに安定し、成功結果とIDの対応が再試行で変わらないと仮定。

別々に記録と表示を確定する場合、表示が起きた直後に記録前の停止があると、記録だけを見る再開処理は表示直前に止まった履歴と区別できない。同じ永続状態で同じ再開手順を選ぶと、両方で表示回数を1にそろえられない。反対順序には表示前に記録が残る欠落例がある。永続結果行を観測可能な出力とし、安定IDの一意記録を結果と同じ原子的処理にすると、再試行での行の再挿入を拒否できる。いつまでも停止する場合の完了は主張しない。

4回の中断位置とその後の完了1回を合成。3方式に各81通りの同じ中断列を与えた。記録先行で欠落40、表示先行で重複40、原子的な方式で欠落・重複0。Leanの3命題は原子的方式の再試行回数と、同じ再開処理では区別不能な2履歴の回数を同時に1にできないことを証明。`check.py` と `lean Restart.lean` で再現。

`python3 -B sqlite_check.py` はSQLite 3.55.0で、挿入前、コミット前、コミット後に別プロセスを即時終了させ、同一キーで再開する27通り、計135プロセスを実行。最終結果行は全27通りで1行。観測は一意キー付きの確定DB行。外部UIの表示、一度きりの任意な副作用、実SDKまたはネットワーク、電源断や機器障害での保証は未検証。SAT・SMTは今回未実行。封印環境の environment.json は不在。

既知性は [Birrell・Nelson 1984 §3.2](https://birrell.org/andrew/papers/ImplementingRPC.pdf#page=12) の呼出IDと重複除去に関連。ここでの観測は再起動後のローカルDB行であり、原著のRPC配達保証との双方向の同値と新規性は未確認。
