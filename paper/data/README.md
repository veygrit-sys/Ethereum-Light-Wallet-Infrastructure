# Ethereum light wallets | Recalculation tables | 2026-12-24
# Ethereum 軽量ウォレット論文・図表の再計算

[統合試験の固定版 / Fixed integration snapshot](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/commit/ee258937a329f34f87f29e61ce2ce929da89c5f7)

ZIPを展開し、4表と同じフォルダで次を実行します。Python 3.10 以降の標準ライブラリのみを使います。  
Extract all files. Run this command in the extracted directory with Python 3.10 or later. Only the standard library is used.

```sh
python3 check.py
```

## 日本語

最後の `PASS` は同梱ファイルの整合と、保存した測定値からの集計を確認したことを示します。証明の復元、Heliosの起動、通信や時間の再測定は行いません。固定版は統合試験の参照先です。4表は同日版の統合キットの該当記録から抽出しました。アドレスや元の実装は含みません。

| 表 | 読み方 |
| --- | --- |
| cache.csv | 64口座と7スロットの照会を固定。Aは26,682,736、Bは26,682,808。キャッシュは常にA由来。循環窓512条件と別抽出128条件。後者は組合せだけを変え、同じ2ブロックを使用。subset_id は窓の開始位置または抽出番号。 |
| restart.csv | 過去の88時点ごとに共有と新規を別プロセスで1回ずつ比較。readUs は13項目の検証済み読取りまでのローカル時間（マイクロ秒）。共有から新規を引き、昇順44番目を採用。age_s はブロックの時刻差。 |
| million.csv | 合成100万口座で5照会規模と2順序。削減率は各行で重複ありの圧縮長を基準に計算。verified は記録済み照合件数。 |
| w10.csv | 別の9時点の全量と共通応答の本文長。共通応答の総量に失敗時点の全量を加え、全512集合で全量予算と比較。各時点の失敗率1/4と対ごとの独立を仮定した3分布も検算。 |

長さはバイト単位です。Aの32口座循環窓64条件で、昇順の連続区間を各区間の最大値に切り上げる総費用を最小化します。2段階の上限を固定し、32口座の行だけに適用しました。上限超過は生の長さを維持し、他の保持数では丸め列を空欄にしています。全量を F、差分の平均を D とし、確率 p で全量を1回だけ取り直すモデルの期待量は D + pF、損益分岐は 1 − D/F です。wins は p = 0.5 で全量より期待量が小さい条件数です。再取得率と丸め後の通信量は仮定上の値です。

## English

The final `PASS` verifies package consistency and arithmetic on recorded measurements. The script does not reconstruct proofs, run Helios, or repeat network or timing experiments. The link above anchors the integration experiment. These extracts come from the integration kit of the same date. They omit account identifiers and the original implementations.

| File | Interpretation |
| --- | --- |
| cache.csv | Fixed panel of 64 accounts and seven slots. Targets A and B are blocks 26,682,736 and 26,682,808. Every cache comes from A. The 512 circular and 128 held-out cases reuse the same blocks. Only cache subsets are held out. The subset ID is the starting offset or draw number. |
| restart.csv | One pair of separate processes per prior cache, 88 pairs. Each readUs measures local work through the verified readout of 13 fields, in microseconds. Sort shared minus fresh times and use rank 44, counting from one. Age is the gap in block timestamps. |
| million.csv | One million synthetic accounts, five query counts, two orders. Savings use the compressed repeated-node size in the same row as denominator. The verified column is the archived match count. |
| w10.csv | Full and common body lengths at nine separate heights. For each of 512 failure sets, add its full retries to the common total, then compare with the all-full budget. Three example distributions share marginal failure probability 1/4 and pairwise independence. |

Lengths are bytes. Fit the minimum total after rounding contiguous sorted groups up to their maxima on the 64 circular A cases with 32 cached accounts. Apply the two fitted ceilings to all 32-account cases. Oversized frames keep their raw length. Padding columns are blank for other widths. For a full frame F, mean delta D and one full retry with probability p, the expected size is D + pF. The break-even probability is 1 − D/F. Wins count cases strictly cheaper in expectation at p = 0.5. Retry rates and padded lengths are modeled.

## 元記録 / Source records in the integration kit

- cache.csv — windows.json, transfer.json, expected.json
- restart.csv — legacy/restart/measured/trials.csv
- million.csv — legacy/million/encode-deterministic.csv and decode-deterministic.csv
- w10.csv — inputs/comparison.json

SHA256SUMS はファイルの変更検出用です。配布元の本人確認はできません。  
SHA256SUMS detects file changes. It does not authenticate the publisher.
