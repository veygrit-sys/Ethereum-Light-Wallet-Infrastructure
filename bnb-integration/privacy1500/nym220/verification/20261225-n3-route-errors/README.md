# PW-A02-01-10　経路ラベルの誤りを含む有限台帳

2026-12-25。[原票](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee9a3fccd2319793d9d325b4dcd5954185299850/bnb-integration/privacy1500/questions.tsv)と[二重台帳の欠測監査](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/803269acec6de3cb04efeb56b3006c9fe7699353/bnb-integration/privacy1500/nym220/verification/20261225-n3-two-ledgers/README.md)に続く。対象範囲 S は独立に確定し、同一IDを統合したあと、保護ラベル p 件、直通ラベル d 件、不明・欠測 u 件が互いに素で、S=p+d+u。保護ラベルには最大 e_p 件の直通、直通ラベルには最大 e_d 件の保護を許す。互いの誤り数を結ぶ制約は置かない。

真の保護件数の可能値は p−e_p を0で切った値から p+min(d,e_d)+u までの全整数。前向きには保護ラベル内の保護、直通ラベル内の保護、未確定ラベル内の保護を足す。逆向きには、3つの整数区間の和が端点間の全整数を含むことを、許容範囲の左側から順に割り当てて得る。Lean・Stdが両方向を確認。S>0 なら S で割った値が保護率の識別集合。p=7、d=1、u=4 では誤り0なら7/12〜11/12、各分類に1件の誤りを許すと1/2〜1。欠測の上限とラベル誤りの上限は別の証跡が要る。

`python3 -B check.py` は759条件と48,640の真値割当を検算。`lean Errors.lean` は両方向と公理。`python3 -B solvers.py --cadical /path/to/cadical --z3-library /path/to/libz3.so.4` は6試行の固定例で真の保護件数2〜5がSAT、0、1、6がUNSAT。CaDiCaLは試行別、Z3は3区分の件数。誤り上限が独立に確認できない場合、または同じ試行を2区分で数える場合は、この範囲を運用上の保証としない。実通信、誤り上限の測定、速度とメモリの比較、封印ゲートは未実行。

誤分類を含む部分識別の関連一次文献は [Molinari 2008](https://doi.org/10.1016/j.jeconom.2007.12.003)。同論文の確率的な誤分類行列と、この離散的な件数上限の原著同値は未確認。新規性は認定しない。
