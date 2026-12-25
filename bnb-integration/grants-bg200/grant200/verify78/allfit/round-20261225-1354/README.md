# 固定額・変動額の全件受理と詳細出力

2026-12-25。固定版 85dbcbfaa8efaacc661bf2d72c9adf3368ca78b3 の allfit を基準とする継続検収。元のBFR、BG200、G150、G200、Verify78の分類・件数を継承する。

1桁・2桁の正規10進数に絞った検査と、順序付きの請求IDを使う候補を実装した。文字数と UTF-16 の順序が厳密に増加すれば重複は起きない。金額は文字単位で検査し、正確な整数範囲で差し引く。条件が外れれば旧詳細版を使う。明示的な残額文字列、全判定、理由、元の受理行を返す。候補は単一安定入力・安定ポリシー前提。二段階版は検査と残額の確保、出力生成を分けたが、どちらも計時内に済ませる。

## 10万件の主比較

数字ID、100,000件全て受理、固定額1と変動額 1 + (43i mod 97)、単発上限97、総額上限は各列の和。Node 24.24.0、Linux x64、各12回の同一実行内の中央値、単位ms。

| 出力と比較方法 | 固定額 | 変動額 |
|---|---:|---:|
| 固定版SDKの予約と受理ベクトル | 13.861 | 12.428 |
| 旧詳細版と受理ベクトル | 13.653 | 14.657 |
| 新詳細版と受理ベクトル | 13.969 | 13.684 |
| 固定版SDK＋詳細出力アダプタ | 56.031 | 61.679 |
| 軽量版の受理ベクトル | 2.853 | 2.955 |

候補は予約処理単体を両条件で上回る基準に未到達。主比較の組別勝数は固定6/12、変動5/12。別の8回比較では固定14.150→12.467 ms、変動12.534→13.100 ms。二段階版は23.443、42.865 msで、同じ比較の既存版・新詳細版を下回った。接頭辞付きIDでは両条件でSDK予約単体より遅い。主比較の新詳細版p95は45.031、18.588 ms、ピークRSSは93,748、94,448 KiB。SDK予約単体の対応値は16.347、19.178 msと92,072、92,360 KiB。

詳細出力アダプタはSDKの reserve 後に spent を読み、行別の残額と判定を作る。SDK自体にこの出力契約があるという解釈はできない。両詳細出力では金額・残額・行・順序の一致を検査した。アダプタは合成入力で既知の認可条件を再検証しない。行のスコープや重複も検査する候補全体との汎用SDK同値は未確定。

JSON入出力の別試験は、入力JSONのパースと詳細出力のシリアライズを含む。固定額の詳細アダプタ→新詳細版384.417→313.691 ms、変動額354.460→442.463 ms。各4回。変動額の旧詳細版は296.735 ms。変動額の末尾1件拒否は旧48.631→新80.093 msの退行。半数受理・末尾拒否では全詳細出力が独立期待値に一致した。軽量版は別集計。10倍達成・本番レイテンシ・リクエスト上限については実証していない。

## 正確性と再現

各候補に対し既存の319バッチ27,714位置と追加76バッチ868,088位置を比較し差分0。無効ポリシー12断面も拒否。測定試行では毎回、独立のBigInt式で受理・残額・受理行を全数再確認。固定版SDKは 9ccb752beeaabe699810aac748e028dac965d247。単一の合成トークンアドレス用シムを使用。対象は予約と表示用の詳細アダプタで、署名・外部送金・実RPCを含まない。

Lean 4.30.0 Stdで減算の範囲、2桁上限、残額検算の同値を再現し、公理ログを保存。形式化の範囲はNat上の算術。JavaScript実装とSDKの全体同値、封印環境とSMTは保留。既存Grant150の6件とGrant200 Round1の20件もローカル再実行。Stage1、Grant150 1,000条件、Grant200 1,600条件、Round1 統合60条件を再現。78件全体の外部依存は今回は再実行していない。

再現は旧allfitと性能用依存を同じ構成に配置し、BNB_BUDGET_SOURCEを固定版SDKの2ファイルのディレクトリへ設定。python3 -B bench.py main、io、fault、splitの各出力を別JSONLへ保存し、python3 -B report.py measurements.jsonl io.jsonl fault.jsonl split.jsonl を実行する。候補の差分テストは python3 -B differential.py review および python3 -B differential.py split。生データと既存結果を混ぜない。次は末尾拒否時の全再評価を避ける設計と、JSON変動額の退行原因を分ける。

## English evidence note

Both detailed implementations retained full decisions, balances, and reservation rows. Across the 100,000-row all-accepted numeric-ID trials, the new detailed medians were 13.969 ms for fixed amounts and 13.684 ms for varied amounts. Raw pinned SDK reservation plus verdict projection took 13.861 and 12.428 ms. The detailed SDK wrapper benchmark and the JSON parse/serialize benchmark are separate comparisons. For the latter, the new candidate regressed on varied amounts. The raw SDK performance target remains unmet. These synthetic counters establish regression behavior, rather than production throughput or third-party reproducibility.

## 受領したC++版との関係

並行して反映された固定コミット 45a4f059d93cb008bed13c5f95b517011da1c2be の tenfold と日英補足論文第2版を受領。C++の専用JSON経路は、それぞれの追試で通常JSON＋既存SDK予約との比較が10倍を超えている。これは上記のJS予約比較の未達と別の判定。通常JSON＋既存SDKと、同じ高速入出力に既存予約を追加した対照との差も分ける。他の実行との倍率は作らない。

C++固定ソースを再ビルドし既存569件を再現。新たに変動額100,000件で、正規入力に加えて末尾拒否・末尾追加フィールド・末尾の項目順変更・複数受取先・不透明ID・安全整数を超える金額を比較した。全出力バイトと件数を一般JS経路と照合する。専用経路の到達は計時外の対照コールで確認。所要時間は同一プロセス内3回の参考値。独立プロセスのSDKとの倍率には流用しない。再現は TENFOLD_BUILD を設定して固定の tenfold/native/build.sh でビルド後、node native-fallback.mjs。

7条件とも100,000行の全出力が一般JS経路と一致。非正規6条件では専用経路を使わなかった。末尾拒否は99,999件受理で一致し、参考中央値169.370→202.240 ms。末尾の追加フィールドも保持した。C++版の固定・変動額の追試CSVを再集計し、通常JSON＋SDK予約対比17.76倍・19.17倍、同じ高速入出力に予約を加えた対照比2.28倍・2.79倍を確認。今回の再集計は実行の追加標本ではない。
