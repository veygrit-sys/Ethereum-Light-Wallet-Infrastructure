# 決済予算SDKの20倍速・メモリ半減試験

2026-12-25 JST · 非公開の研究用実装 · BG200。1回の入力は10万件。対象は決済前の予算判定とその履歴で、送金、署名、RPC、外部サービスの呼び出しは行わない。

## 第4版の結果

[並行処理の実装・追加検証](pipeline/) · [条件別の判定](pipeline/audit.csv) · [バッファーサイズの独立試験](studies/20261225-1445/)

同じ10条件で判定とファイル出力を並行処理した。2回とも中央値が20倍を超えたのは10条件、各回12組中11組以上の安定基準を満たしたのは4条件。最大RSSは全10条件で89.62〜91.94%削減した。大整数・変動額・拒否混在は書き込みを分けた追試でも未達。任意の文字列IDに広げると負荷が変わる。主試験、UTF-8の予備試験、2種類の追試を別々に記録している。

## 第3版の結果

**10条件すべてでの安定20倍は未達。ファイル入出力試験では全10条件で最大RSSを87.7〜91.8%削減した。** 下表の合格数は、各試験の2回の測定を比較し、同じ条件が両方で合格したときだけ加算したもの。4試験は同じ入力を再利用するため、件数は合算しない。

| 試験と測定区間 | 安定20倍 | 最大RSS半減 | 両方 |
|---|---:|---:|---:|
| RAM上のファイル読み込みから出力確定まで | 0/10 | 10/10 | 0/10 |
| 同じNode上で、入力バイトの解釈から全応答バイトの書き込みまで | 4/10 | 8/10 | 4/10 |
| 数値末尾を持つIDの追加試験。上と同じ区間、8受取先だけ | 5/6 | 6/6 | 5/6 |
| 上記のID索引でファイル入出力を含める。8受取先だけ | 0/6 | 6/6 | 0/6 |

メモリ上の基本条件で固定額41.33倍・39.85倍、変動額40.98倍・40.58倍。大整数の単一受取先も両合格。保留混在の小額条件で最大RSS削減率が約49.1〜49.2%にとどまった。追加試験では非連番、複数受取先、保留混在に大整数を加えた変動額が24.71倍・23.77倍でも、20倍に届いた組は9/12と10/12だった。最も遅い回は247.92 ms。元の一般経路の結果を追加試験で置き換えない。

[日英補足論文](../../../../../paper/bnb/) · [2回の判定表](audit.csv) · [ファイル入出力](results.csv) · [メモリ上の入出力](memory/results.csv) · [IDの追加試験](accelerated/results.csv) · [ID索引とファイル入出力](accelerated/files/results.csv) · [比較対象の固定版](https://github.com/bnb-chain/bnbagent-sdk/tree/9ccb752beeaabe699810aac748e028dac965d247/typescript/src/x402)

### 10万件のファイル入出力

各セルの倍率は初回 / 追試で、同一回の既存SDK側の中央値をC++側の中央値で割ったもの。削減率は最大RSSの比較で、全条件・両回を通じた範囲。値を別の試験と組み合わせて倍率にしない。

| 負荷 | 固定額 | 変動額 | 受理数（固定・変動） |
|---|---:|---:|---:|
| 連番・単一受取先 | 28.50 / 30.12 | 27.64 / 35.61 | 100,000・100,000 |
| 非連番・8受取先 | 17.34 / 17.05 | 18.72 / 16.97 | 100,000・100,000 |
| 大整数・単一受取先 | 25.89 / 24.37 | 21.41 / 23.43 | 100,000・100,000 |
| 非連番・8受取先・保留混在 | 13.62 / 15.17 | 13.91 / 12.08 | 71,000・71,005 |
| 上記に大整数を追加 | 14.19 / 12.32 | 15.03 / 12.80 | 71,000・71,005 |

通常の固定額は初回11組、追試10組で20倍以上。変動額は初回10組、追試12組だった。両回とも各11組以上という安定基準にはいずれも未達。大整数の固定額は初回のC++の最大値が189.56 msだった。最も遅い観測も残している。

### ID索引とファイル入出力の追加測定

8受取先の6条件について、同じ数値末尾索引を使ったC++版と同じSDKアダプターを新たに288回測った。いずれも最大RSSは88.56〜91.43%減少した。全件受理時の中央値は固定額で28.76倍・25.80倍、変動額で29.62倍・26.68倍。保留混在では固定額21.42倍・23.48倍、変動額20.97倍・19.89倍。さらに大整数を使うと固定額16.57倍・18.61倍、変動額16.23倍・17.06倍だった。両回の各12組のうち11組以上を満たした条件はない。入力別の件数、各出力の長さ、ハッシュと、処理時間の外れ値を含む全組を保存した。メモリ上の実験と別に評価する。

### 何を測定したか

- 過去の [10倍速試験](../tenfold/) と [項目順・末尾保留の調査](../allfit/round-20261225-1354/) を引き継ぐ。今回の比較用アダプターは、行スコープ、受取先、重複、正規十進表記、単発上限、残額を照合し、受理対象ごとに既存の SessionBudgetTracker.reserve を呼んで、最後に tracker.spent と照合する。残額の事前確認で予算超過の例外処理を除く。全履歴の生成とJSON変換も含む。viemの代替は数字だけの単一テストアドレスに限定。既存SDK単体の処理時間を抽出した試験ではない。
- [入力生成と独立計算](fixtures.py) はPython整数で累計し、[全入力・応答のSHA-256と件数](manifest.json) を固定した。固定額は1、変動額は 1+(43i mod 97)。大整数は各金額と上限を 2^231+11 倍。単一受取先は10進連番。8受取先は共通接頭辞と非連続の並べ替えた数値を使う。混在時は各10件に再送と許可外受取先を1件ずつ入れ、上限を全要求額の71%の切り捨てとする。先に保留したIDは消費しない。
- 各独立プロセスで同じ入力を読み、全件の判定、保留理由、受理時の残額文字列、受理済み行を順番どおりに含む同一JSONを生成。両側の出力サイズと全バイトのハッシュを毎回、計時後に判定。実行順は交互、各12組を2回。各回のp95は最近順位で最大値。中央値比が20以上かつ12組中11組以上で20倍以上を両回で満たすときだけ「安定」とする。メモリは両回とも候補の最大プロセスRSSが既存側の半分以下の場合に合格。これは今回の内部目標。公式助成基準ではない。
- [ファイル試験](observations.csv) はLinuxのRAM上のファイルシステム /dev/shm で、読み込み開始から一時出力の書き込み・クローズとリネーム完了まで。起動とライブラリのロードは除外。プロセス起動を含む別の wall_ms も収録。C++は入力をマップして出力を分割し、Nodeは通常のJSON処理を使う。両者のRSSはランタイム込み。ディスク同期や永続化、ネットワーク、実取引の性能には換算できない。
- [メモリ上の試験](memory/observations.csv) は同じNode実行環境で入力Bufferを用意し、双方とも入力バイト数の3倍＋64の領域を事前確保して先頭の入力長2倍分を初期化。JSON解釈から全出力バイトの書き込みまでを計時。ファイルの取得・書き出し、領域の初期化は除外。RSSには含む。wall_ms は検査のためのファイル出力も含むため、倍率の算定には使わない。領域の予約量と常駐量は異なる。
- [追加試験](accelerated/observations.csv) では同じメモリ上の手順で8受取先の6条件を独立して再測定。全IDに共通する接頭辞と正規の数値末尾を検証できるとき、受理済みIDを1ビットずつ保持。使用範囲外のIDが1件でも現れたら汎用経路で再判定。8 MiBの仮想領域を予約し、偏りのあるIDで実際のRSSは変動する。ファイル試験とは分けて解釈する。

## 実装と検証の範囲

- [index.mjs](index.mjs) の reviewFile(src, dst) は別ファイルを使い、検証後に出力先を置換。reviewBytes(input, scratch) は通常の変更されないBufferと、必要に応じて別の作業用Bufferを受け取る。戻り値の bytes は作業用領域を再利用するまで有効。入力や出力先は他処理と共用しない。時計は試験用の0に固定。JSONの順序、非ASCII、エスケープ、追加項目など[専用処理](native/)の条件を満たさない場合は既存JSの詳細版に戻し、無効なポリシーや構文は失敗として扱う。異常入力時には必ず戻り値か例外を確認し、バッファを直接判定結果扱いしない。
- 計算は正規十進文字列の uint256 に対応。大きな値は基数10^16 の5個の整数に分割し、比較後に繰り下がりを計算。入力金額の変換キャッシュは文字列の完全一致を確認。一般IDはハッシュ値に加えて長さと原文を照合。判定は再送、スコープ、ポリシー、予算の順。先頭の拒否で打ち切らない。入力は合成データで、申請件数や新規数学問題として再計上しない。
- [Leanの19定理](formal/) は累計額と残額、受理済みID、受取先、保留順序、分割再開、任意桁の減算を検証。[追加の11定理](accelerated/formal/) はIDの数値末尾とビット位置の対応・更新・所属判定を検証。Stdのみの照合で、封印済みMathlib環境による全研究の認証は行っていない。パーサー、メモリ確保、全機械語の同値性は対象外。
- Leanの実行結果、既存JS、C++を494バッチ3,489行で比較。[整数の照合](formal/limbs.txt) では64ビットの符号なし繰り下がりをZ3で検査し、入力・計算・文字列復元を71,609組で確認。その他のテストとは重複しうる。[C++試験ログ](native/tests.json) と [API試験](api-checks.json) を参照。
- [Rust比較](rust/) は既存のRustとC++ソースを固定。RustコンパイラとGCCのRust用フロントエンドがないためRustは未測定。疎なIDでC++側の4条件を検査済み。外部ビルドサービス、課金、実ネットワーク接続は使用しない。

## Local reproduction

Run from this directory on Linux x86-64 with Node 24.24, Python 3.12 with assertions enabled, and g++ 14.2. The short example requires the parent JS reviewer in this repository. No signing service, key, chain or SDK installation is needed for that example.

```sh
export BUDGET_BUILD="$(mktemp -d)"
sh build.sh
node demo.mjs
```

[Expected result](demo.json) shows a denied request retried after a different successful booking. The last two IDs in the reserved sequence are inv-98 and inv-120. Inspect action on each entry.

For a check of archived speed results only, run `python3 -B audit.py`. For the full local checks, set LEAN to the absolute path of the pinned Lean 4.30 binary with adjacent CaDiCaL, install the matching local Z3 library beforehand, and run `sh check.sh`. This regenerates all ten fixtures in a private temporary directory and compares their complete serialized responses. It checks both native algorithms, the JS fallback, the arithmetic differential tests and the theorem receipts. The Rust driver runs only when a local compiler is available. All success counts are scoped to these fixtures. The output explicitly identifies an unavailable Rust toolchain.

For new observations use a disposable copy, preserve the existing CSV files outside that copy and give the runners empty targets. Set BNB_BUDGET_SOURCE to the absolute directory with the two pinned upstream files budget.ts and errors.ts. Use a private directory on a memory filesystem for FRAMES. In a repeat session the summary CSVs must be saved separately from the raw observation files.

```sh
export FRAMES="$(mktemp -d /dev/shm/budget.XXXXXX)"
python3 -B fixtures.py "$FRAMES" | cmp manifest.json -
python3 -B bench.py --run "$FRAMES" "$BUDGET_BUILD/review"
python3 -B bench.py --memory --run "$FRAMES" "$BUDGET_BUILD/review"
export BUDGET_BUILD="$(mktemp -d)"
sh accelerated/build-memory.sh
python3 -B accelerated/compare.py --run "$FRAMES"
python3 -B accelerated/files/compare.py --run "$FRAMES"
```

Runs in a shared executor may vary. No time outliers were trimmed. The closest predecessor uses a different cost boundary and a different SDK adapter. Do not divide this run by a timing in an older report. The use of the fixed token shim, one synthetic policy per batch, a static clock, and pre-generated inputs limits external validity. Output is evidence for an offline decision, never an authorization to pay.

## 毎時研究

[第4版の優先事項](pipeline/#毎時の優先事項)を先に確認する。ローカルRustが使える際は pipeline/rust/run.py と同ディレクトリの audit.py で大整数・任意IDの実測を検査する。既存の毎時研究のBNB作業に限り、上位の優先順位、費用ゼロ、非公開条件を維持する。差分のある実装・新しい根拠・再現環境を先に確認し、旧実験と元IDを保存。次の順で進める。

1. 10条件の入出力、保留理由、残額、受理順をPython整数・既存JS・実装で照合。実装の変更に対応するLean、SAT、SMTも実行し、使用不能な環境は待ちとして記録。無関係な計測や空コミットを繰り返さない。
2. 固定額と変動額の双方で、ファイルとメモリ上の入出力を区別して検査する。特に非連番・複数受取先、保留混在、大整数の組合せを優先。受理履歴を省かず、同じ境界で12組×2回の20倍安定基準と最大RSS半減を判定。起動込み時間、p95、外れ値、拒否率と退行を残す。異なる試験の最速値をつなぎ合わせない。
3. accelerated/files/results.csv の複合・変動の2組と3組を出発点に、ファイルの書き出し、変動額の文字列化、ID末尾特化の適用範囲と末尾不一致の再走査を個別に調べる。JS代替経路、非ASCII ID、ほぼ全件拒否、受理率の異なる未使用の入力列も検査。既存SDK側も共通化できる処理は共通化して比較する。
4. ローカルのRustコンパイラが使えるときに限り rust/compare.py の組別測定を実行。未測定値の代入は禁止。数値処理単体の優位は入出力込みの達成数に含めない。検証済みの差分のみ、研究枝・日英論文・関連資料に反映。外部提出、公開、課金、実資金、鍵、実チェーン接続、新規ジョブは対象外。
