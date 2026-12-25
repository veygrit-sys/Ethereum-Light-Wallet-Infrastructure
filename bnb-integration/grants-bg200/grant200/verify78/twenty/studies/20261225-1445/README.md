# ファイル出力チャンクの比較 · 2026-12-25

BG200:B11 / G200-A20の限定追試。固定版fc3cd19c68e539a3967cf86349e788e88914cad8の数値末尾索引を、同じ128 KiB出力チャンクの対照と512 KiB候補にビルド。512 KiBが実験で変更した唯一の定数。予約SDKの固定ソースと詳細入出力アダプター、入力、出力、時計、量、ID索引、総額上限と処理規則は各組で共通。

Linux RAMファイルシステム内の読み込みから一時出力のクローズと置換までを計時。両者とも全応答のバイト数と独立のPython基準によるSHA-256に一致。ファイルを同期して電源断後の永続化を保証する試験ではない。4条件×12組×2回×3方式で計288観測。各条件100,000行。常駐量はプロセス最大RSS。

| 条件 | SDK＋詳細入出力の中央値 ms | 512 KiBの中央値 ms | 20倍倍率 | 20倍以上の組 |
|---|---:|---:|---:|---:|
| 基本固定 | 325.44 / 327.24 | 10.31 / 10.67 | 31.56 / 30.68 | 12 / 11 |
| 基本変動 | 324.79 / 332.42 | 9.17 / 9.33 | 35.42 / 35.61 | 12 / 12 |
| 大整数・8受取先・拒否混在、固定 | 393.09 / 400.57 | 21.80 / 20.69 | 18.03 / 19.36 | 3 / 4 |
| 同、変動 | 398.38 / 402.50 | 23.33 / 22.32 | 17.08 / 18.04 | 4 / 4 |

基本は両回で固定と変動が安定条件を達成。最大RSSは基本固定で15932 KiB、基本変動で16036 KiB。比較側は188,628〜189,556 KiB。複合でも半減を満たした。512 KiBは128 KiBより約384 KiB大きく、固定の中央値では旧チャンクのほうが速い。512 KiBの複合変動p95（12回の最大）は142.82 / 232.73 msで、旧チャンクの29.98 / 29.60 msから退行。512 KiBの一律採用は保留。元の10条件に残る6条件はこの追試の対象外。

別の計測器付き128 KiB版を5回ずつ走らせた。複合の総時間22.36〜22.64 msに対し、書き込みコールを含む出力関数の中央値は6.36〜6.44 msで、クローズ＋置換は0.03 ms前後。出力へのコピーや残額の文字列化は出力関数の計時外。計測器付きの値には測定コストがあり、相関もある。次は広い桁の残額文字列化と判定を個別に測り、出力バイト数と同時に追う。

## Evidence for the English supplement

At 100,000 rows, the 512 KiB candidate met the two-round 20× and half-RSS gates for the fixed and variable base fixtures. The baseline includes the pinned SDK reservation logic and full file I/O. The mixed wide-integer fixtures failed the speed gate, and the variable fixture regressed at p95 versus the 128 KiB control. These are same-host RAM-filesystem results. The additional evidence is appended here so it can be cited without overwriting the previous Japanese and English paper.

## Reproduction

Run from twenty with fresh output storage, fixed BNB_BUDGET_SOURCE, and fixtures.py's input directory on a RAM filesystem. Invoke python3 -B studies/20261225-1445/write-study.py FIXTURE_DIR EMPTY_OUTPUT_DIR, then python3 -B studies/20261225-1445/report.py OUTPUT_DIR. The 20 observations in profile.jsonl are separate and not pooled into the paired runs. Node 24.24.0, g++ 14.2.0, Python 3.12. Rechecked the 10 archived full-output fingerprints, 494 batches through both native paths, 30 Lean dependency traces and the arithmetic regression under fixed locally installed tools. Rust remains uncompiled and unmeasured because rustc is absent. The sealed integration manifest was unavailable. No new problems or solved-count increments.
