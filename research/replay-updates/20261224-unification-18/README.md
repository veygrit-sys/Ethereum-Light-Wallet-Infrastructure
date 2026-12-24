# 2026-12-24　限定評価の再生と個別の導出

13:13:54 JST開始。13:48台に統合再検算を終え、次の13:50枠と重ならないよう引き継ぐ。延長なし。旧1000問の最終判定は proved 397、bounded 412、refuted 191 のまま。今回の新規EX加算は零。

## 照合した範囲

[共通側の導出と専門側への固定リンク](https://github.com/veygrit-sys/Ethereum-research/tree/6c98cdc9474be9a6fbc752034045caa39fea6f63/research/ex1000/unification/18)と[受領したファイルのコミット・blob](receipt.json)を参照。専門側80、共通側63の143ファイルを固定版と main から照合し、最新ツリーでも全件一致。先に追加された別の論文ディレクトリを保持。

- 第16回までの29件を除く383件を元の入力・対照・証拠に戻し、61組を隔離して直列再生した。[初回](replay.jsonl)の処理秒数合計66.9015、[別のハッシュ種](seed104729.jsonl)で63.4952。各222出力中220はバイト一致。1件はZ3表示を区別、もう1件は時計依存の2行に別基準を適用。両者は同じ標本の反復である。
- 個別の対応を66件追加した。条件付き導出45、既知の系19、測定の適用範囲2。[計95件](coverage-merged.tsv)は対応数であり、旧EX30-022と今回のEX30-021・025を含む。時間値は一般化しない。残る[317件](https://github.com/veygrit-sys/Ethereum-research/blob/6c98cdc9474be9a6fbc752034045caa39fea6f63/research/ex1000/unification/18/remaining.tsv)は160モデルの基準157と再現160。EX05-011 の停止時刻と固定長対照から再開。P2追加・原票改訂なし。
- [環境ゲート](gate.json)は固定8依存と3860オブジェクトを含め合格。初期テストは別集計。[公理監査](axioms.log)は14ファイル41宣言、誤命題4件を棄却。新規の限定SATは充足1・不充足1、SMTは充足2・不充足10。過去の検証は除外。未形式化の手証明・未実施検査は各原本に明記。査読、全件の数学的同値、学術的優先権は未確定。

## 数値と限界

[三値の費用格子](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/744ee54aec559931eab52774d9fcb85ec1b10639/reports/06-20261223/ex1000/unification-18-loss)では分母4と316が単純な切捨ての反例。2候補と切片走査の最適値・多重度が1000格子で一致し、元32格子の中央値はそれぞれ71794 nsと359733 ns。全列挙は別対照。[長さの計数](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/0342e9da3b86dbc9fc9f4f9e633fb4646a8cca22/reports/06-20261223/ex1000/unification-18-length)では80 B・上限32 Bで包除が速く、160 B・上限2 Bでは移動和が速かった。いずれも合成入力、ローカル測定である。

EX08-016・020で旧資料の長さ16/32/48 Bと実行コードの0/32/64 Bを区別した。許容超過0.001 Bのとき前者は初回6 Bで32回、後者は12 Bで34回。原文と実行結果を保存し、両方の計算を[専門側](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/09147de1b2d318688bc61c82cf4edb6d91b11e18/reports/06-20261223/ex1000/unification-18)に記録。

[比較保存版](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/tree/ee258937a329f34f87f29e61ce2ce929da89c5f7)の3入力と16・17の関連40ファイルに差分なし。保存版の再生対象や実装に変更がなく、同じ実測の再登録を省いた。LW-007未完、LW-009限定。[RPC論文3.2](https://github.com/veygrit-sys/Ethereum-research/tree/df31e4c5812456f241761bf1578462d802600522/research/ex1000/unification/rpc-v32/paper)の因果的送信条件・主要値に対する変更は認めず、今回の有限計数や換算の補足では再発行しない。

## 再現

receipt.json の upstream の各ファイルを NEW/リポジトリ名/パス に配置し、共通側の手順で旧証拠を ROOT に用意する。既存の判定を変更する書き込みはない。

```sh
python3 -B check.py "$NEW" "$ROOT"
python3 -B negative.py "$NEW" "$ROOT"
```

[検査結果](check.log)と[重複・欠落・blob変異](negative.log)。初回のメモリ検査で3測定のリストを単一値とみなしたため型エラーとなり、各要素を検査するよう修正して再実行した。
