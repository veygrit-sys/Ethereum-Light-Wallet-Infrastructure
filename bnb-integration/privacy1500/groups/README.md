# Privacy 1500 の作業順

[map.tsv](map.tsv) を wave、難度、ID順に読む。元の questions.tsv はIDで結合。元の状態と番号は保存した。2026-12-25時点の横断整理で、別のVeyChain問題集を含まない。

|wave|件数|作業|
|---|---:|---|
|0|20|Nym SDK予備試験2、経路停止10、経路網羅率8。経路台帳と停止位置を最初に確定|
|1|100|Nym向け基礎。単回と反復、三回の和、決定木を先に参照|
|2|100|Nym向け残りの応用。正解表→失敗ケース→実測|
|3|650|他の基礎。共通計算を引用し、特に分野別5番を個別検討|
|4|315|他の応用の正解・分類群・衝突の確認|
|5|315|他の応用の障害試験と負荷比較|

wave 0〜2 が元の Nym-first 220件。wave は推奨順で独立実験は並列可。difficulty は元のP0〜P3の数字。共通作業はG1 情報量460、G2 属性選択260、G3 分野固有の離散問題30、G4 業務正解と分割365、G5 状態変化と障害215、G6 費用と負荷150、G7 Nym経路20。41手順の再利用を想定し、異なる事例の合格判定は共有しない。

- Ethereum-research の research/privacy1500/groups に work.tsv（全手順）、lemmas.md（L1〜L4）、classes.tsv、finite.tsv、nym-triples.tsv と再計算コード。classes欄は通常、故障の順で集計表を参照。B9では重みを変える入力の帰属が別途必要。
- Veygrit-Research の research/privacy1500/groups に partition.py、Ethereum-Light-Wallet-Infrastructure の bnb-integration/privacy1500/groups に coverage.py。いずれもPython標準ライブラリ。各リポジトリのmap.tsvは担当分のみ。
- method の trace は操作履歴、oracle は独立正解表、bench は性能測定、domain/circuit は個別の離散証明、counts は操作別回数を要する。support は有限結果finite 610、共通導出derivation 75、合成予備試験pilot 2、個別証拠待ちopen 813。完了判定の変更はない。
- 再構築する場合は作業用ディレクトリで out/0,1,2 に上記の基礎、製品、通信順で questions.tsv を配置し、groups/0,1,2 を作り groups/0 に finite.tsv を置いて python split.py。カタログの入力コミットは c9a75a1c40、ae5c32f46a、c8377f5efb の順。

## 着手する20問の判定
1. PW-A02-01-01/02 は親ディレクトリの node nym.mjs で再現済み。観測が総回数だけで操作等確率という仮定を外すと再測定が必要。
2. PW-A02-01〜10の末尾05は、各操作で停止箇所、停止後送信数、直通への切替数、誤成功数を別々に記録。先のSDK停止36例は部分証拠。OSや依存サービスの経路は未確認。
3. N3は全送信の照合表を作り、種別、宛先分類、試行、経路証跡、例外理由、欠測を記録。IP原文は残さない。python coverage.py で小規模の全割当を照合。例として保護7、直通1、不明2なら70〜90%。未登録フローも別記する。実Nymを通った証明には使えない。
