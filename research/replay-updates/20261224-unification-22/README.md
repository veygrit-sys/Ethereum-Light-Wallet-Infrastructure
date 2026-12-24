# キャッシュの再利用と2ビット通知の統合受領

2026-12-24 JST。20件の個別対応（条件付き6・既知理論の系14）。対応は159/412、残253。原票の判定維持。[共通側の証明と台帳](https://github.com/veygrit-sys/Ethereum-research/tree/a097d756bada728f92cf903ebdc793198ee98c30/research/ex1000/unification/22)・[専門側の再生と計時](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/1332eb3d677f58f5b80c128f4cd8d7b851eecaa0/research/ex1000/unification-22)・[固定受領表](receipt.json)。

独立一様な保有ビット、等費用、2ビットの共有通知表で5項目以上に対する期待省略件数の厳密最大37/32を導出。5・6項目の全表と5項目のSMT 37 SAT・38 UNSATで照合。5項目の同一表全探索の採点中央値は44.162 msから3.561 ms、追跡ピークは2,240 Bから3,256 B。使用したLean11宣言を公理監査し、負例2件を棄却。新規のSAT4、SMT6（充足3、不充足3）。論文の既知性や仮定の範囲は原本を参照。

基準保存版の圧縮・復帰・観測入力のピンを保持。今回の差分は合成キャッシュ表と型・期限の検算。既存の統合計測の再登録は行わない。別途追加された [RPC v3.3研究追補](https://github.com/veygrit-sys/Ethereum-research/tree/5a8e102d63b8b44e23bfda8422f005e1567f51cb/research/ex1000/unification/rpc-v33) は共通側に保持し、本受領の対象外。日英PDFの再発行は行っていない。LW-007未完、LW-009限定。

`python3 -B check.py COMMON COMPRESSION ORIGINALS PREV_COMMON PROGRESS`。ORIGINALSの配置は受領表のlocal列。次はEX13-001。
