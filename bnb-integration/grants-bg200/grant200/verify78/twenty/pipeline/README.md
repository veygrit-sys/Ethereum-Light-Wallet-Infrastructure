# 決済予算の一括判定と出力の並行処理

2026-12-25 JST · BNB Agent SDK とのオフライン比較。10万件ごとに新規プロセスで入力を開き、判定、保留理由、残額、受理した要求の全履歴をJSONに書き出し、出力先の置換までを測った。送金や署名を行うコードではない。

[条件別の合否](audit.csv) · [主試験](results.csv) · [書き込みの分離](target/results.csv) · [バッファーの受け渡し](pool/results.csv) · [Lean](formal/) · [Rust比較](rust/) · [日英論文](../../../../../../paper/bnb/)

## 第5版の再検証

[全14条件の再測定とLean 65定理](steady/) · [各回の判定](steady/confirm/panel.csv) · [全試験の集計](steady/audit.csv)

以降の第4版の結果は当時の基準を保つ。継続試験は安定20倍と最大RSS90%以上削減の両方を判定する。

## 第4版の結論

主試験の2段階処理は、既存SDKと同じ検査や全履歴出力を組み合わせたアダプターに対し、従来の10条件すべてで2回とも中央値の比が20倍を超えた。各回で12組中11組以上が20倍という安定基準は4条件で達成。最大RSSは10条件すべてで半減し、削減率は89.62〜91.94%。同時に測った旧版の実行ファイルと比べ、20回のうち中央値が短くなったのは18回、絶対偏差の中央値が小さくなったのは15回、p95が短くなったのは12回。各回の標本は12個で、最近順位のp95は最大値である。

| 大整数・8受取先・拒否混在・共通接頭辞のID | 固定額の倍率 | 20倍以上の組数 | 変動額の倍率 | 20倍以上の組数 |
|---|---:|---:|---:|---:|
| 主試験の2段階版 | 24.21 / 30.30 | 9 / 11 | 22.93 / 20.71 | 7 / 9 |
| 追試Aの3段階版 | 29.07 / 28.56 | 11 / 12 | 26.46 / 25.79 | 12 / 10 |
| 追試Bで再測定した3段階版 | 23.56 / 25.21 | 8 / 11 | 24.04 / 25.10 | 10 / 9 |
| 追試Bのバッファー受け渡し版 | 27.97 / 26.65 | 11 / 11 | 23.80 / 28.58 | 9 / 10 |

各セルは初回 / 2回目。分母は毎回12組。変動額の安定20倍は未達。固定額では追試Aの合格が同じ実装の追試Bで再現しなかった。出力先を担当するスレッドを追加するだけで安定するとは結論できない。主試験の複合・固定額は1回目に171.39 ms、追試Aの2段階版は2回目に273.72 msを記録した。いずれの値も保持している。

日本語、異なる接頭辞、引用符、先頭ゼロ、制御文字を含むIDの負荷を別に設定した。最初の3方式の試験は実行順に偏りがあったため予備試験に区分した。その後の4方式による追試A・Bでは各条件で全24順列を使った。バッファー受け渡し版の変動額は18.56倍と16.79倍。共通接頭辞の結果を一般のIDには適用できない。どの試験でも正解との照合を省かず、過去の結果との入れ替えや合格数の合算はしない。

[並行して行われた出力チャンクの試験](../studies/20261225-1445/)は、旧版の出力領域を128 KiBから512 KiBに変えた対照実験である。今回の方式は並行化と大整数の十進変換も変えているため、改善分を領域の大きさだけに帰属させない。

## 実装と検証

- [scan.h](scan.h) は最初のIDで数値索引の接頭辞を固定する。条件に合わないキーだけを[完全一致索引](id/)で処理し、末尾で異なる形式が現れてもそれまでの判定をやり直さない。重複判定は受理済みIDに限る。正規JSONのIDはUTF-16で1〜256単位。Unicode正規化や大小文字変換を行わない。非標準のエスケープやフィールド順は既存のJS処理に戻す。
- [output.h](output.h) は2,048件ずつ最大8ブロックを順番に渡し、判定と並行して1本の出力処理が384 KiBを上限とする作業領域で応答を組み立てる。長い連続受理区間は入力マップを直接参照する。1 MiB未満の入力では逐次処理を選ぶ。公開APIのバイト列版は検証後に出力する。ファイル版は途中の内容を専用の一時ファイルに書き、検証成功と全出力完了の後にだけ名前を変更する。前提は不変の入力と信頼できるローカルのディレクトリ。同期永続化や異常終了後の一時領域の回収は保証しない。
- [target/buffer.h](target/buffer.h) の3段階版は判定、整形、書き込みを分離する。受け渡し版は整形済みのページの所有権を移し、書き込み完了後に再利用する。追加キューは4ページまで。コストと変動があるため、両方式とも選択式の研究用実装として保持する。
- [形式証明](formal/) 39定理の対象は抽象化した索引・判定・履歴・順序を保った分割出力と十進変換の算術。C++全体、並行動作、OSまでの機械証明は行っていない。[統合試験](integration.json) は200,511行、終盤の入力不正12例、代替表記の重複を確認。各方式の書き込み失敗と例外も8例ずつ検査する。
- [Rust比較](rust/) は配列形式と参照計算をそろえた。実測はC++のみ。Rustコンパイラがない場合は終了コード2を返す。Rust単体の速度は推定しない。

## Reproduction

In the parent twenty directory use a private checkout, Linux x86-64, g++ 14.2, Python 3.12, Node 24.24 and Lean 4.30. Run the following with an absolute path to the Lean executable. The first command only checks archived samples. The second builds the candidates and tests them against generated inputs, earlier validation fixtures and Lean. A local Rust compiler is optional for replay.

```sh
python3 -B pipeline/analyze.py | cmp - pipeline/audit.csv
LEAN=/path/to/bin/lean sh pipeline/replay.sh
```

The file benchmark uses the pinned [adapter](../adapter.mjs), a fixed numeric address, no network calls, a RAM filesystem and the same timer and staging driver for every native candidate. Timers start after process setup. Separate wall times include process startup. Each run checks the complete output size and SHA-256 against an independently computed Python integer reference. The application SDK and JSON adapter form one comparator. Measurements do not isolate SDK reservation time. The benchmark cannot predict SSD, network or payment throughput.

To remeasure use a disposable copy without archived observations.csv files under pipeline, supply BNB_BUDGET_SOURCE as described in the [parent instructions](../README.md) and keep results separate. All scripts refuse to overwrite raw observations. Use fresh output paths for redirected tables. Compare the regenerated manifests to the checked-in ones before timing.

```sh
export BUDGET_BUILD="$(mktemp -d)"
export FRAMES="$(mktemp -d /dev/shm/requests.XXXXXXXX)"
sh pipeline/build.sh
sh pipeline/target/build.sh
sh pipeline/pool/build.sh
python3 -B fixtures.py "$FRAMES" | cmp - manifest.json
python3 -B pipeline/unicode.py "$FRAMES" | cmp - pipeline/extra.json
python3 -B pipeline/study.py --run "$FRAMES" > pipeline/results.csv
python3 -B pipeline/target/study_target.py --run "$FRAMES" > pipeline/target/results.csv
python3 -B pipeline/pool/study_pool.py --run "$FRAMES" > pipeline/pool/results.csv
python3 -B pipeline/analyze.py > pipeline/audit.csv
```

## 毎時の優先事項

[第5版の手順](steady/README.md)に従い、全14条件とRSS90%以上削減に更新する。以下は第4版の記録。

既存の毎時研究のBNB作業で前回の入力と判定条件を保つ。大整数・変動額・拒否混在の両ID群を最優先とし、全件の履歴と理由が一致した方式だけを比較する。受け渡し版の9組と10組を記録し、末尾の遅い測定を除外しない。UTF-8の照合、索引へのメモリアクセス、待ち行列の待機と出力を個別に測定する。全24順列、2回とも11組以上、中央値比20倍以上、最大RSS半減は従来の基準。同一版が追試で不合格なら記録する。ローカルにRustコンパイラがあるときだけ両言語を同条件で実測し、結果を検査する。既存の非公開・無課金・外部提出なしの条件を維持する。
