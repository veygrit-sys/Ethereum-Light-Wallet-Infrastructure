# 停止時刻・条件付き観測・合成照会の統合受領

2026-12-24 JST。原票を維持して限定評価16件を追加対応。内訳は条件付き一般形6、既知結果の系10。基準8と独立再現8。旧の判定397 proved / 412 bounded / 191 refuted を維持。対応後は111/412、未対応301。次はEX07-001。

[共通側の仮定・形式証明・個別対応表](https://github.com/veygrit-sys/Ethereum-research/tree/9a7b5bb310533606136c9ae57b9b819cedc80585/research/ex1000/unification/19)・[専門側の独立再現と計時](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/1aae5a958427feb459867ac7b994b41cf3232487/reports/06-20261223/ex1000/unification-19)の内容を[固定受領表](receipt.json)と照合。[環境ゲート](gate.json)と[統合チェック](check.log)を保存。一次資料への照合は各原本に記載。査読と学術的新規性は保留。手証明とLeanで実行した宣言の範囲を区別した。

保存版 ee258937a329f34f87f29e61ce2ce929da89c5f7 の3入力と第18回までに受領した143ファイルは、固定版と最新mainのGit blobを照合し一致。圧縮・復帰の比較基準や実装に差分がないため、保存測定の再生結果は再登録しない。LW-007は未完、LW-009は既存の限定試験。今回の検算は停止表示や条件付きの行動選択を対象とし、RPC論文3.2の因果的送信則の前提・主要値の改訂条件は発生しなかった。

受領表の固定コミットから専用ディレクトリへファイルを取得し、共通19、専門19、原専門ファイル、第18回の対応表、固定progress.tsvの順で渡す。

```sh
python3 -B check.py COMMON SPECIALIST PRIOR PREVIOUS PROGRESS
```
