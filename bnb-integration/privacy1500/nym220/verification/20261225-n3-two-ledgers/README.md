# PW-A02-01-10　二重台帳を照合した欠測数

2026-12-25。[原票](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/8602bb0cf78e0ceaa9937a2f85001a710a2f6ea7/bnb-integration/privacy1500/questions.tsv)と[独立に閉じた送信範囲](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/4e8492a24fff2f3565fdccf3f1cecc5273e89b2c/bnb-integration/privacy1500/nym220/verification/20261225-n3-watermark/README.md)に続く。観測者は台帳照合担当者。実際に送信された試行を表す同一の有限範囲 S と、再送を区別する安定した試行IDを仮定する。2つの台帳で個々のIDの重複・範囲外を拒否する。2台帳が独立に欠測するという確率仮定は置かない。

左に a 件、右に b 件、共通に t 件あれば、両方にない試行数は S+t−a−b。IDの照合ができず件数だけの場合の範囲は max(0,S−a−b) から S−max(a,b)。順方向は左右を「左のみ・右のみ・両方・どちらにもない」に分ける。逆方向は候補の欠測数から t を復元し、4区分へ割り当てる。範囲内なら4区分の件数はすべて非負整数で、合計が S になる。S=4、左右2件ずつでは、同一のID2件なら欠測2、別々のIDなら欠測0。範囲 S の根拠がないときは保留。保護または直通の確認は別の入力であり、両台帳の被覆だけで経路の種類を判定できない。

Lean・Stdで整数の等式、欠測0の同値、重複件数不明時の外側の境界を証明し、公理一覧を保存。境界の全整数を達成する逆構成は上の手証明。`python3 -B check.py` は合成21,845組・204件数条件、異常入力3種。`solvers.py --cadical /path/to/cadical --z3-library /path/to/libz3.so.4` は同じ4スロットをCaDiCaLのID別真偽、Z3の4区分件数で独立に表現し、欠測0〜2は可能、3・4は不可能と照合。定理は有限集合の包除。個別原著の同値と新規性は未認定。

83,334の同じ合成台帳行を7回処理した中央値は集合7.44 ms、bytearray 11.19 ms。別測定のPython追跡ピークは4,850,344 Bと100,321 B。稠密なID範囲でのローカル比較。実通信、実環境のID照合の真正性、経路台帳そのものの完全性、共通固定ゲートは保留。
