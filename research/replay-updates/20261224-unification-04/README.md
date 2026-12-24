# 統一研究04　5リポジトリの一括検査

[固定した68ファイル](pins.tsv) ・ [一括再生](verify.py) ・ [今回の実行結果](results.txt) ・ [前回の判定と履歴](../../current.md)

2026-12-24 JST。今回の実装はすべて研究用。原票の判定と既存の受領記録を保持した。旧版の記録に対する新しい観測は増えていない。

| 分野 | 結果と適用条件 | 固定した資料 |
|---|---|---|
| LW-003・005　反復照会 | 未知の二つの補対率で高い方が2/3以上1未満、独立な要求、観測は順序付き送信ビット列だけ。整数1個で任意の有限長の最小期待送信数を達成 | [証明](https://github.com/veygrit-sys/Ethereum-research/tree/f744edd7e3c99f4e0a67036fae5ee7defef3b42d/research/ex1000/unification/04/queue) ・ [6枠の実装](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/5e1a0563838c25af2324c6f7d33b8380cbf0ea7c/reports/06-20261223/ex1000/unification-04) |
| LW-001・004　証明圧縮 | 固定の64口座、7スロット、2ブロック。640条件全ての応答と長さを照合。両対象を知った事後設計とAで選んだ場合を分離 | [再生](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/14fe7b00662baab0bda04f6b34cc95c37db050ce/research/ex1000/unification-04) ・ [2対象の最適化](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/blob/14fe7b00662baab0bda04f6b34cc95c37db050ce/research/ex1000/unification-04/robust.md) |
| LW-002・006　復帰 | 合成の負荷配分。再利用可能な場合は候補を照合、それ以外は最適配分を動的計画法で再計算 | [実装と負例](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/0bef40dd61ec096f1c2b8b896b13e700757a2662/research/ex1000/unification-04) |
| LW-008　一般化 | 重点17件中16件は仮定を付けて一般形を導出。実測1件は観測を保持して計測設計の誤差を別に証明。限定412件は200モデル・原票・参照コミットを照合 | [共通の結果と範囲](https://github.com/veygrit-sys/Ethereum-research/tree/f744edd7e3c99f4e0a67036fae5ee7defef3b42d/research/ex1000/unification/04) |

## 判断に関わる比較

- 送信時点に関し、要求率1/4と3/4の6枠で、期待送信数は全枠送信6に対して10125/2048。未加工の出力の全変動距離203/256が0になった。完全履歴・要求数・整数残高の3方式で全64入力と両率の128出力確率が一致。63個の規則変更を全て検出した。表を含む分布計算の追跡ピークは29,808 Bから20,456 Bへ減少。個々の要求や送信内容を秘匿する一般保証を含まない。
- キャッシュはA（26,682,736）から作成する。Aの情報のみで32口座を選び、B（26,682,808）で測った圧縮後は119,732 B。比較対象の循環窓64通りの事後最小から126 B減。16口座では106 B増えた。過去の表は[固定CSV](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/67b513e317427571d989fea9f599d898aa97d158/paper/data/cache.csv)である。
- 32口座で両対象を既知とした場合、圧縮前の各RLP項の合計に関する最大不足は2,977 Bから最小515 Bへ改善。圧縮後のA / Bは82,125 / 119,732 Bから82,785 / 117,875 Bへ変化した。A側で増加する。圧縮後の最適性と将来データへの有効性は未確認。
- 復帰側の配分は12,286例の直接列挙と固定乱数200例で検査。40時点の合成入力で半数再利用時は1件あたり5.259 msから2.642 ms、全件再計算時は5.150 msから5.350 ms。入力構成に依存する。いずれも専門側が保存した測定値で、統合の回帰では計時の一致を要求しない。

## オフライン再現

5リポジトリを同じ親ディレクトリの下に元の名前で置く。この更新を含む統合リポジトリと表の固定コミットに対応する4リポジトリを使う。コードは対象ファイルのGit blobを確認し、一致したものだけを一時領域に複製する。統合リポジトリのルートから実行する。

~~~sh
python3 -B research/replay-updates/20261224-unification-04/verify.py
python3 -B research/replay-updates/20261224-unification-04/verify.py --formal
~~~

Python 3.12.16、PyCryptodome 4.8.0、zlib 1.4を使用。2番目は[固定環境](../../verification-env/)を有効化し、Lean 4.30.0とMathlib、libz3を使って実行した。6ファイル計53宣言の公理とZ3の5組を照合した。後者の実行には前者の検査を含む。専門側の手順の厳密な出力比較には同じ圧縮器が必要。検査対象のpolicy.pyを一時コピーで1バイト変更すると実行前に停止することも確かめた。検証手順にリモートアクセス、ブロック取得、ウォレット鍵は不要。

## 未完の項目

LW-007の端から端までの統合は未完。LW-009は限定試験。今回は保存済み実行層データの再生と合成モデルの比較である。新規のメインネット接続、Heliosの新規実測、外部査読、学術的先取権の判定は行っていない。以前の論文や元の1,000件の判定を変更していない。GPTを使用した。次回は原票の隣接問題、条件を変えた反例、既存理論との重複および別ブロックの検証を個別に評価する。
