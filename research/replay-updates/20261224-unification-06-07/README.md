# 統一研究03形式化・05・06・07 — 差分受領

2026-12-24 JST 10:50枠（実開始10:52）。[04の受領](../20261224-unification-04/) を保持する。[固定25ファイル](pins.tsv)、[差分監査](receipt.json)。固定版とmain、実行したローカル原本のblobが全て一致。04の68ピンもローカル固定コピーで一致。03と05は既実績の再生であり新規判定・新標本としない。

| 項目 | 今回の受領／範囲 | 固定根拠 |
|---|---|---|
| EX08-022（03/formal） | 全有限グリッドのHellinger最小解→TV最小解。同一版26宣言、厳密算術・SAT/SMT再生一致。1077固定overlay olean照合。逆包含・他の出力支持へ拡張しない。 | [03形式化](https://github.com/veygrit-sys/Ethereum-research/tree/50d6ca7af60bd2fa82465d24effffdce761645d4/research/ex1000/unification/03/formal) |
| EX17-020（05） | 独立ビット列の補完率一意性とTV上界。26宣言、厳密算術・SAT/SMT・離散化計算を再生一致。計時は再生で変動し新標本扱いしない。 | [05](https://github.com/veygrit-sys/Ethereum-research/tree/bac5549539397fcbccad71eb236db0061449ed61/research/ex1000/unification/05) |
| EX17-017（06、LW-003/005） | q∈(0,1/2]の補対率モデル。全長の緩和Bellman最適性と有限尤度差を分離して検証。34宣言。確率過程から緩和条件への接続、反射表示の全長橋渡しには手証明・有限検算を含む。 | [06](https://github.com/veygrit-sys/Ethereum-research/tree/4bca8aa4813f41eb555fcbddaff961e2f0d6fcf8/research/ex1000/unification/06) |
| EX22-015（07、LW-002/006） | 非負整数所要時間・独立有限分布の期限残量式の全件数正確性と順序不変。16宣言。原4/27、合成検査器の同入力比較と依存負例。 | [07](https://github.com/veygrit-sys/Ethereum-research/tree/af9df08017723676096d853b95f1bc02ccff302e/research/ex1000/unification/07)、[復帰側原本](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/b758b46e4eadaa66c93b77d041ee9a6b076ac8e8/research/ex1000/unification-07) |

今回新たに実行した06・07：Lean50宣言公理監査、SAT71（SAT53、UNSAT18）、SMT12（SAT3、UNSAT9）。有限SAT/SMTを一般証明に転用しない。03・05の受領再生、共通ゲート、元標本は新規加算しない。合成期限96では全多項式6.615ms→残量DP3.050ms、Python割当ピーク29,440→8,700B、期限300では10.336msへ悪化。既存ウォレットの本番性能差ではない。

## 回帰とベースライン
保存版 [ee2589](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/tree/ee258937a329f34f87f29e61ce2ce929da89c5f7) の3入力は固定・main・ローカル全て同一。保存版の入力目録と結果のblobもmainと同一。保存版のdocs手順は保存ブランチに保持（mainへ自動マージしていない）。04以後のQuery-Privacy・CompressionはHEAD不変。Recoveryは検査器と文書・結果3ファイル追加のみで、基準実装は不変。従って旧基準の実データ再生は反復せず、成功版を保持。新規差分は各証拠のオフライン実行と上記再生で照合。sources.json、verification_latest.json、feedback.json の基準ピンと測定は維持する。

再現する際は同じ親の個別リポジトリでpins.tsvのblobを検査後、各READMEのコマンド（03は固定overlayとMetricの依存）を使用。固定環境ゲート11.63秒成功。公理監査は変更対象に限定。計時値の完全一致は要求しない。

## 判定数と次の課題
原票progress.tsv最終状態：397 proved、412 bounded、191 refuted、P0/P1残0。重点17件の16条件付き＋1計時別命題は不変。04の追加系EX17-016に加えて、05/07は元same-model-onlyの別ID2件に条件付き一般形を追加。04時点394件→392件がこの一般化・対応索引で未完（原問の残数・完全形式化率ではない）。EX17-017・EX08-022は既集計の一般化を強化しただけ。次の優先はEX35-020。その後、同モデルの派生・対応未確認分。学術的新規性保留、外部査読なし、LW-007未完・LW-009限定。新しい実測標本・統合の主要値変更なしのため論文再発行なし。他ジョブ変更なし。
