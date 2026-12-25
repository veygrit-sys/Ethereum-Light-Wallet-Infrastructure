# 全件受理時の性能目標 / All-accepted budget review

2026-12-25 JST · Internal offline work · P0 within the BNB payment workstream.

**目標**　固定額・変動額の両方で、10万件を全件受理するときに、詳細な判定出力を維持して既存BNB Agent SDKの予約処理より短時間で処理する。いずれか一方の改善や軽量版だけの改善で完了にしない。

**今回の判定は継続。** 同じ実行内の比較で数字IDの固定額は中央値で上回った。変動額は約7.8%遅かった。英字接頭辞付きのIDは両方で遅い。軽量版は別インターフェースとして扱う。

| 10万件・数字ID | 既存SDK | 直前の自作版 | 新しい詳細版 | 軽量版 | 詳細版が既存より速かった組 |
|---|---:|---:|---:|---:|---:|
| 固定額 | 10.8054 | 53.2306 | 9.4224 | 2.6708 | 9/12 |
| 変動額 | 10.6500 | 70.5783 | 11.4780 | 2.8272 | 4/12 |

単位はms、12回の中央値。固定額でも最も遅い回は既存18.794ms、詳細版20.369ms。変動額では既存14.790ms、詳細版23.859ms。12回の順位法p95は最大値に等しい。詳細版のピークRSSも既存より大きい。英字接頭辞付きIDの4回の参考試験では固定額13.09対23.20ms、変動額11.33対22.01ms。実運用の性能や他の分布での優位性は未確認。

[先行論文](../../../../../paper/bnb/) · [今回の生データ](measurements.csv) · [集計](results.csv) · [初回の集計](initial/results.csv)

## 継続研究の判定方法

1. 既存の無料・非公開・オフライン条件を維持する。実装または根拠に差分があるとき、先に test.mjs と check-extra.mjs を再生。正しくない候補は速度比較の採用対象から外す。従来と同じ有効ポリシーで受理、理由、各残額、受理履歴を照合し、桁あふれと重複を拒否する。
2. 達成判定用の主比較は先行論文と同じ10万件の数字ID、全件受理。金額1または 1 + (43i mod 97)、単発上限97、総額上限は各列の正確な合計。12組の中央値が両条件で既存より小さいかを調べる。同じ測定で既存、直前の自作版、詳細版、軽量版を独立プロセスで交互に走らせる。p95、最大RSS、組別の勝数、接頭辞付きIDの結果を隠さない。
3. 変動額での残額文字列生成と出力オブジェクトの確保、文字列IDの比較を優先調査。大きな整数、IDの長さ・順序、終端での拒否、半数拒否の退行も調べる。既存と同じ詳細出力を維持し、出力の後回し、検査省略、都合のよい測定だけの採用は禁止。候補が改善したら別実行で追試してから安定達成を判断する。
4. 過去の申請書と論文は各版の測定記録に対応する。新旧の異なる実行同士で倍率を作らない。新結果は日付と根拠を添えた別ファイルで保存。権限のない外部通信、公開、送金、署名、課金は行わない。

## Implementation and evidence

The experimental detailed path validates the policy once, checks each request scope, recipient and amount, and retains each decision, string balance and accepted row. A strict increase of (UTF-16 length, then code-unit order) implies ID uniqueness for that batch. If order, an amount, or another check fails, the tentative output is discarded. The general path processes the batch from the beginning and keeps replay precedence. This can add work on late failures. Small canonical decimals use exact safe integers. Limits or per-request ceilings above Number.MAX_SAFE_INTEGER retain the earlier BigInt implementation. No RPC, authorization, signing, cross-batch storage, or real settlement.

Use plain stable JSON request objects and a valid policy with a fixed clock and an array of nonempty allowed recipient strings. No getters, concurrent mutations or interleaving. An invalid policy or clock throws before any output. This differs from prior per-row holds for some invalid configurations. A caller must handle the exception as a failed review. The candidate does not replace the deployed code. Compact mode returns one verdict byte and one reason code per request and the final balance only. Its success does not satisfy the detailed target.

The staged numeric-only optimization in initial/ used a stricter numeric ID order. Its two detailed medians exceeded upstream. The new length-first comparison accepts more ID types. Compare within each run only. The archival copy of initial/compact.mjs was executed in the parent directory. To reproduce it, substitute it there in a disposable checkout. The generated worker uses the earlier sample driver after substituting imports, fixture and projection code. The SDK comparison is reserve only, using the original numeric-address shim. Whole SDK and network speed are out of scope. All four methods receive the same inputs, 3 x 1,000 warmups, 4 balanced method orders repeated three times for the main trial and once for the secondary. Each measured vector was compared with 100,000 expected acceptances. No result was dropped.

## Local reproduction

In this directory, with Node 24.24.0 and Python 3.12 on Linux x64, use `sh check.sh` for differential checks and archive reaggregation. For an independent run, use a disposable copy, set BNB_BUDGET_SOURCE to the absolute path of the two original SDK files per ../performance/README.md, move measurements.csv out of the copy and run `python3 -B bench.py`, then `python3 -B report.py`. The script refuses to replace an existing raw log. Keep input hashes and host information with any new run. A rerun on the same host is not third-party reproduction.
