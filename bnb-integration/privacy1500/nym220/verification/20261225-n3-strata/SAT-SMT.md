# 区分別欠測の独立SAT・SMT検査

[手証明とLean](README.md)の合成例に限定した追試。CaDiCaLは各候補枠の選択をブール変数で、Z3は区分ごとの件数を整数変数で表した。双方で6判定が一致。区分上限1・3と全体上限2では総数2はSAT、3以上はUNSAT。全体上限を外すと4はSAT、5以上はUNSAT。最初の区分上限も外すと5はSAT。上限を欠く条件の変異を個別に検出した。

再現は `python3 -B check_solvers.py --cadical /path/to/cadical --z3-library /path/to/libz3.so.4`。使用版はCaDiCaL 2.1.2とZ3 4.13.3.0。初回記録の「SAT・SMT未実行」は当初の範囲。本追試で追加した範囲は上記の合成入力のみ。実経路の上限と封印ゲートの状態は未確認。
