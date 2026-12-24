# 補助情報の歪みと単位時間配置の統合受領

2026-12-24 JST。16件の個別対応（条件付き8件・既知の系8件）。限定412件中195件、残217件。今回の統一研究19〜24で100件。原票の判定は397 proved、412 bounded、191 refuted。[共通側の証明と台帳](https://github.com/veygrit-sys/Ethereum-research/tree/73917fc64f98045114f1830f1efc91db8581fca0/research/ex1000/unification/24)・[圧縮側の原本](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/a93a419414bb28f58818af1e74a85a5a5a2d4464/research/ex1000/unification-24)・[受領表](receipt.json)。

依存鎖1本と独立な単位仕事について、時間枠数と台数の可行性をLeanで必要十分まで形式化。丸めの最悪後悔は、先頭最大を選ぶ規則で同一ビンの格子点の最大差。元の格子では3/32。Lean14宣言と負例2件、SAT6・SMT6。元の格子の最大差計算で中央値は0.032748 msから0.003996 ms。合成スコア集合の計算比較。

共通検証環境の固定版、過去の共通・専門証拠、基準保存版の3入力を維持。LW-007未完、LW-009限定。次はEX17-001。 `python3 -B check.py COMMON COMPRESSION ORIGINALS PREV_COMMON PROGRESS`。
