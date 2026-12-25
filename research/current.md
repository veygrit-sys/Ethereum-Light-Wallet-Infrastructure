# Current GitHub research snapshot (2026-12-24 JST)

## 2026-12-25 JST　TEN-R01/R05　有限帯域と保持上限の合成追試

順序と辞書失効時の全量再取得を同じ合成入力で比較。保存版の3入力blobは同一。Round5の保存試料再生と論文比較は保留。[統合記録](replay-updates/20261225-ten-bandwidth/README.md)。

## 2026-12-24 JST　EX22-015　有限時間値の単一成功経路

各工程で成功値を一つ指定する任意の有限アルファベットに閉形式を拡張。詳細隣接分布を保存する達成構成をLeanで検証。成功値が複数の例では二値集約が上限を0から1/2に広げる。合成の性能比較を収録。

[共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/d0ce975a07552f69b66cd6801d935ac037c0af2e/research/ex1000/unification/88-receipt) [統合記録](replay-updates/20261224-unification-88/README.md)。

## 2026-12-24 JST　EX22-015　隣接分布を固定した全工程成功率

二値工程時間・期限0の全成功確率を任意有限長で厳密に特徴づけ、全履歴への持ち上げを形式化。合成96工程で既存フローと閉形式が [161/200,899/1000] に一致。正の期限と実運用の性能は未評価。

[共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/43da5be43be630ab7737fcc0e1b4fb05af182209/research/ex1000/unification/87-receipt) [統合記録](replay-updates/20261224-unification-87/README.md)。

## 2026-12-24 JST　EX17-020　周辺率区間と交換可能な対照分布

任意有限長での候補縮約と二枠の厳密な最適値をLeanで検証。周辺率区間 [1/20,3/4] のとき基準率2/5、最悪TV 59/100。実装評価と旧判定の更新は対象外。

[共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/4b38cec98f9ffb83c197f1241cf26adc9c10e0d6/research/ex1000/unification/86-receipt) [統合記録](replay-updates/20261224-unification-86/README.md)。

## 2026-12-24 JST　EX17-020　固定周辺率と交換可能な観測列

任意有限長の交換可能な二値列で、TVの最大化を高々二つの成功回数に縮約。二枠で周辺率1/2の例は最適最悪TV 1/2。条件付き独立の第80回とは観測分布の許容範囲が異なる。原問の判定を維持し、実装の性能評価は保留。

[共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/21d09dad11b825adb73ae857272625ef580e7ba5/research/ex1000/unification/85-receipt) [統合記録](replay-updates/20261224-unification-85/README.md)。

## 2026-12-24 JST　複数期限の観測と期限後の最小ビット費用

固定した複数の観測期限について、次の観測期限から逆算する上界を各深さで同時達成する。期限後も含む正確な生成・停止確率・最小期待ビット費をLean 35宣言で監査。受理率1/3・期限3の期待費用は17/8で、各未確定枝で同じ閾値法を続ける9/4より小さい。補助検算は656組、SAT 3/3、SMT 6/12。実通信と本番性能は未評価。 [専門証拠](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/a1a165a66ae99746b8e3c172d009c7b19d8c9f32/research/ex1000/unification-84) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/b145ee7be31447439e236d18ff63676f9bfe9623/research/ex1000/unification/84-receipt) [統合記録](replay-updates/20261224-unification-84/README.md)。

## 2026-12-24 JST　指定期限だけを観測する標本生成

指定深さmまでに終了したかだけを観測する場合、上限となる期限葉の両出力数を2ᵐ⁻ⁿで除した切り捨てが、任意のn≤mで同時達成できる。受理率1/3・m=2では1ビットで半分が終了、2ビットで3/4が終了。実際の停止深さを公開すると1ビット終了は不可能。Lean 13宣言、155条件、SAT 2/2、SMT 4/4。複数期限、一般の期限後継続、実時計測は対象外。 [専門証拠](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/0598a7863627184391664ab53e2244c91cd9895f/research/ex1000/unification-83) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/2123fd794e8f9ab66d52c6a39b010a524744a1ec/research/ex1000/unification/83-receipt) [統合記録](replay-updates/20261224-unification-83/README.md)。

## 2026-12-24 JST　出力と停止深さの独立を課したビット費用

出力を読取ビット数から独立にする場合、既約分母bに対する最小未終了確率は (2ⁿ mod b)/2ⁿ。全深さで達成する親子ラベルまで確認。受理率1/3で期待値8/3ビット、停止の独立性を課さない場合の2ビットと区別する。Lean 43宣言、58,311接頭辞、SAT 5/3、SMT 9/9。実装計時は合成30,000入力に限定。 [専門証拠](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/82d51a392789e94533eb22e21f955434d704147a/research/ex1000/unification-82) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/a55075fcf095beac754f07bbbeebd61a9d67db52/research/ex1000/unification/82-receipt) [統合記録](replay-updates/20261224-unification-82/README.md)。

## 2026-12-24 JST　非二進有理受理率の最小停止尾

二進有理数でない受理率では有限の接頭辞で全枝を確定できず、未終了確率は各深さで2⁻ⁿ以上。閾値法は各深さで等号を達成し、受理質量が目標確率へ収束、期待消費は2ビット。Lean 25宣言、厳密53,144接頭辞、SAT 5/3、SMT 9/5。長い一致を意図した合成60入力の整数区間と剰余更新の中央値は103.16→9.37 msで、同じ1,025ビット目に決着した。実装の通常条件や出力と停止時刻の独立性は対象外。 [専門証拠](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/815e05cdbfa47d32e7f8e8ad60d3af6465944927/research/ex1000/unification-81) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/75b187624e2fad1aed06f642183215853b2ae557/research/ex1000/unification/81-receipt) [統合記録](replay-updates/20261224-unification-81/README.md)。

## 2026-12-24 JST　枠別の独立率に対する補完率

枠ごとに事前指定した率が条件付き独立なら、共通区間の最悪TVは上端の個数0,…,nの代表で厳密に計算できる。二枠の可変率では同一率最適点33/100の最悪TVが2457/5000になり、全域最適率は (15−3√7)/20、最適TVは (273−30√7)/400。式・達成・変異をLean 44宣言、メッシュ5,878件、SAT 2/2、SMT 3/3で確認。同一人工9枠の評価頂点は512→10。相関・実装性能・追加観測は別。 [専門証拠](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/88faed531f1722651e31a4d19f315447c954e30f/reports/06-20261223/ex1000/unification-80) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/abc8e84145e14a12bf66730b6f6366642e10015f/research/ex1000/unification/80-receipt) [統合記録](replay-updates/20261224-unification-80/README.md)。

## 2026-12-24 JST　隣接分布を保つ期限超過フロー削減

吸収する期限超過のフローを、直前値と当段値ごとの周辺分布から生存フローを引いた残差に置き換えた。隣接表の整合性と生存行・列容量により全履歴と同じ生存終端分布を再現する。合成18工程の範囲は両方式[0,1/5]、変数711→579、7反復中央値27.98→10.43 ms。ラベル消去と容量を等式にする誤変異は別々に検出。Lean 16宣言、厳密225構成、SAT 3/1、SMT 31/31。既存復帰実装とネットワークの測定は対象外。 [専門証拠](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/4e74aaae7865425b7161e7e80fcb2bbf8f5cf2c9/research/ex1000/unification-79) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/adaa8c02579cec876a22194fd779e69d19e24818/research/ex1000/unification/79-receipt) [統合記録](replay-updates/20261224-unification-79/README.md)。

## 2026-12-24 JST　隣接工程時間の分布を保存する復帰フロー

有限DAGで隣接する工程時間の同時分布を固定した場合、履歴分布と状態遷移フローの間で、全隣接周辺分布および終端状態の分布を両方向に保存する。公平な二値3工程の締切ゼロ達成率は0〜1/4、全工程独立なら1/8。元の独立分布の原問は別に維持。9工程の同一人工入力は19,683変数と306変数で同じ区間[0, 5/12]を再現した。実装の本番速度比較は対象外。固定範囲のLean 11宣言、厳密有理数225照合、SAT 3/5、SMT 16/16、統合回帰28 SAT・3 SMT。 [専門証拠](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/22ed9c49db8345b59139cdeccac403378af49438/research/ex1000/unification-78) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/0dc2de85c9fdec2d28947ef7213fb7ad9f9614a9/research/ex1000/unification/78-receipt) [統合記録](replay-updates/20261224-unification-78/README.md)。

## 2026-12-24 JST　疎な出力長と行別費用

中点条件を満たす疎な支持でもTV最適解包含が成立。行別費用を固定すると等間隔3出力でも包含が崩れる。固定版のLean・SAT・SMTを再生し、既存実測への適用は保留。 [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/3c79c025ac8a58ac273fda9cadbc1edf44722d22/research/ex1000/unification/77-receipt)。 [統合記録](replay-updates/20261224-unification-77/README.md)。

## 2026-12-24 JST　等間隔の出力長における評価距離

EX08-022の等事前・等分母・固定平均で、連続した等間隔の有限支持なら任意の出力数でHellinger最適解がTV最適。疎な支持には第75回の反例がある。固定版の独立検算と統合回帰を受領。 [統合記録](replay-updates/20261224-unification-76/README.md)。

## 2026-12-24 JST　等しい事前確率での距離の最適解

EX08-022の3出力の包含を任意の列和制約へ拡張。4出力では、等事前のままHellinger最適解のTVが2/5以上、TV最小が1/5となる例と無限族を証明。 [統合記録](replay-updates/20261224-unification-75/README.md)。

## 2026-12-24 JST　受理確率の許容区間と乱数ビット数

EX35-020では、許容区間と最初に交わる二進格子の深さで、最悪と期待のビット下限を同時に達成する。元の20ビット条件を照合し、有限木と許容誤差の範囲を記録。 [統合記録](replay-updates/20261224-unification-74/README.md)。

## 2026-12-24 JST　未知の高率区間に対する補完率

EX17-020の独立二値モデルで、区間の両端で最悪TVを評価し、両端のTVを等化する補完が最適。2枠では中点を採る変異に反例がある。 [統合記録](replay-updates/20261224-unification-73/README.md)。

## 2026-12-24 JST　共通刻みを持たない復帰時間の確率区間

EX22-015では、区間内の所要時間の上端と下端を使い、期限成功率の最小・最大を個別に挟める。3合成モデルで検証し、刻み1/32でも幅が残る場合と、期限上の質量が収束を妨げる例を記録。 [統合記録](replay-updates/20261224-unification-72/README.md)。

## 2026-12-24 JST　期限超過後の変数を消去する復帰モデル

EX22-015の有限段モデルで、停止後も工程別の周辺を固定する場合、活動フローに周辺上限を置けば失敗フローを復元できる。期限成功率の上下端を保存し、72工程合成試験では変数を1,473から1,263に削減。 [統合記録](replay-updates/20261224-unification-71/README.md)。

## 2026-12-24 JST　並列復帰での期限成功率を保存する状態

EX22-015の拡張として、固定先行DAG・資源競合なしで、残りの工程が参照する完了時刻を状態に取れば成功確率の達成範囲を厳密に保存できることを検証。3工程では最大完了時刻だけの集約に反例がある。合成DAGで独立検算し、保存再生の3入力をblobで照合した。 [統合記録](replay-updates/20261224-unification-70/README.md)。

## 2026-12-24 JST　任意整数期限の復帰成功率を状態フローで計算

EX22-015で、工程別の周辺制約のもとで状態フローのLPと全履歴のLPが同じ期限成功率を達成するとLeanで証明。共通刻みによる正確な縮尺、独立再構成、合成性能を照合。元の1,000問と限定412件の対応、保存比較の3入力を維持。 [統合記録](replay-updates/20261224-unification-68/README.md)。 一様周辺については既存04の閉形式と1〜14工程の状態フローを比較。 [相互照合](replay-updates/20261224-unification-uniform-crosscheck/README.md)。

## 2026-12-24 JST　任意工程数の復帰期限成功率の達成区間

EX22-015で、直列n工程・各工程の所要時間1〜3・期限n+1における鋭い上下端と全区間の達成をLeanで検証。合成入力の数値LPと独立厳密構成で照合。 [統合記録](replay-updates/20261224-unification-67/README.md)。

## 2026-12-24 JST　任意工程数の復帰期限上限

EX22-015を任意の工程数へ拡張し、各工程の所要時間1〜3・期限n+1で成功率の鋭い上限と達成構成を確認。3工程の固定版に特殊化し、合成入力で累積和による上端計算を全列挙と比較。 [統合記録](replay-updates/20261224-unification-66/README.md)。

## 2026-12-24 JST　異なる周辺分布での期限成功率

EX22-015で直列3工程の固定周辺分布が互いに異なる場合に、期限成功率の鋭い上下端と区間全体の達成をLeanで証明。合成検算、原問の4/27、統合回帰を再生。保存再生の3入力と原問台帳を照合した。 [統合記録](replay-updates/20261224-unification-65/README.md)。

## 2026-12-24 JST　既知率の補完を有限格子から選ぶ

EX17-020で連続等化率の両隣を比較する最適条件、2枠の誤丸め反例、同一候補の厳密評価を追加受領。既受領の原問と元の判定を維持。 [統合記録](replay-updates/20261224-unification-56/README.md)。

## 2026-12-24 JST　二進受理の乱数費用

EX35-020の厳密な二進受理に必要な期待・最悪ビット数を証明し、元の20ビット格子と照合。合成・理想ビット源での結果。被監査412件の対応と元の状態を維持。 [統合記録](replay-updates/20261224-unification-55/README.md)。

## 2026-12-24 JST　EX22-015の期限確率

独立性を保った周辺TV誤差と、周辺を固定して相関を許す対照を追加受領。元の3工程で前者7/216～3/8、後者0～1/2。形式証明と厳密検算を再生。元の判定・保存比較版を維持。 [統合記録](replay-updates/20261224-unification-54/README.md)。

## 2026-12-24 JST　EX17-017の長期誤差

補対する独立要求率と二値観測のモデルで、追加送信費用の極限と最小幾何係数、有限長の厳密計算式を受領。偶奇別の漸近係数は手証明の範囲。元の形式モデルと判定を維持し、実通信の新標本はなし。LW-007未完、LW-009限定。 [統合記録](replay-updates/20261224-unification-52-53/README.md)。

## 2026-12-24 JST　412件の対応監査と追加検証

限定412件の原問対応、200モデルの役割対応、重点17件を監査。EX33-002の最適率の単調残差と初期包囲、EX39-015の任意初期履歴の軌道・終値到達時刻を追加受領。追加結果は既受領IDの精密化。LW-007未完、LW-009限定。日英論文の改訂対象なし。 [統合監査と固定リンク](replay-updates/20261224-unification-audit/README.md)。

## 2026-12-24 JST　EX39・EX40の原問対応

19件を個別照合し、限定412件の対応を完了。全1,000件の元判定を維持。 [EX39受領](replay-updates/20261224-unification-48/README.md)・[EX40受領](replay-updates/20261224-unification-49/README.md)。

## 2026-12-24 JST　復帰段階・容量・期限

8件を個別照合。限定412件中393件、残19件。連続する今回の受領は162件。合成期限、段階、可視条件を検証。 [統合記録](replay-updates/20261224-unification-47/README.md)。

## 2026-12-24 JST　到達・時間順・複製配置

10件を個別照合。限定412件中385件、残27件。時刻付き鎖と端点ラベルは物理到達と区別し、任意地点消去の複製条件を照合。 [統合記録](replay-updates/20261224-unification-46/README.md)。

## 2026-12-24 JST　テンソル・条件付け・誤差伝播

10件を個別照合。限定412件中375件、残37件。任意の行TV誤差からの終端上界と二値達成、符号付き分布修復の等号条件を記録。 [統合記録](replay-updates/20261224-unification-45/README.md)。

## 2026-12-24 JST　被覆・容量罰・等濃度交換

8件を個別照合。限定412件中365件、残47件。環上の最小被覆差、容量罰の同率、交換距離、境界横断費を検証。 [統合記録](replay-updates/20261224-unification-44/README.md)。

## 2026-12-24 JST　離散作用・端点・格子・重み

8件を個別照合。限定412件中357件、残55件。自由端点の厳密最小と格子の丸め残差、費用直線の同率境界を検証。 [統合記録](replay-updates/20261224-unification-43/README.md)。

## 2026-12-24 JST　層化・通過・軌道・尾確率

8件を個別照合。限定412件中349件、残63件。固定周辺の上下端を構成し、独立・完全相関の対照を分けた。 [統合記録](replay-updates/20261224-unification-42/README.md)。

## 2026-12-24 JST　文脈・表示・二値結合

10件を個別照合。限定412件中341件、残71件。共通周辺の二値結合で総長の全変動距離を保存する条件と、上書きの費用を検証。 [統合記録](replay-updates/20261224-unification-41/README.md)。

## 2026-12-24 JST　隔離・再始動・検査順・打切り

10件を個別照合。限定412件中331件、残81件。同一観測での隔離と、独立・相関で最適検査順が異なる合成対照を検証。 [統合記録](replay-updates/20261224-unification-40/README.md)。

## 2026-12-24 JST　費用・起動・保持・予算

8件を個別照合。限定412件中321件、残91件。容量条件、単位、合成ベンチマークの対象範囲を確認。 [統合記録](replay-updates/20261224-unification-39/README.md)。

## 2026-12-24 JST　期限・接続予測・片の再開

10件を個別照合。限定412件中313件、残99件。初成功の費用分解、二候補固定予測の上限と達成、同一根の不足条件を検証。 [統合記録](replay-updates/20261224-unification-38/README.md)。

## 2026-12-24 JST　分散キャッシュの可視性

10件を個別照合。限定412件中303件、残109件。合成キャッシュの最大版、保持差、事象集合包含を再現。 [統合記録](replay-updates/20261224-unification-37/README.md)。

## 2026-12-24 JST　入力受理・コピー・世代・期限

10件を個別照合。限定412件中293件、残119件。対照試験の入力幅とコピー量の範囲を記録。 [統合記録](replay-updates/20261224-unification-36/README.md)。

## 2026-12-24 JST　復旧状態・中断・時点別取得

10件を個別照合。限定412件中283件、残129件。公開の前提と遅延応答の制約を検証し、合成の既知時点列で全列挙と後退再帰を比較。 [統合記録](replay-updates/20261224-unification-35/README.md)。

## 2026-12-24 JST　応答の型・期限・順序

10件を個別照合。限定412件中273件、残139件。独立応答タグ、期限条件、順序つき計数を検証。 [統合記録](replay-updates/20261224-unification-34/README.md)。

## 2026-12-24 JST　復旧制御と終端条件

10件を個別照合。限定412件中263件、残149件。終端を守るBellman比較、確率制約の混合、有限種子の時刻費用を検算。 [統合記録](replay-updates/20261224-unification-33/README.md)。

## 2026-12-24 JST　二観測と予算付き混合

10件を個別照合。限定412件中253件、残159件。2行利得の最適区間、公開タグのTV、型別価格を厳密算術とソルバーで確認。 [統合記録](replay-updates/20261224-unification-32/README.md)。

## 2026-12-24 JST　ロバスト復旧と外部コンテキスト

8件を個別照合。限定412件中243件、残169件。再試行の区間端点、故障集合の個数、取得不能時の保留、事前率による費用差を再生。 [統合記録](replay-updates/20261224-unification-31/README.md)。

## 2026-12-24 JST　共有費用と同時成功率

4件を個別照合。限定412件中235件、残177件。単一開設費の閾値、供給の同時故障に対する容量境界を検証。 [統合記録](replay-updates/20261224-unification-30/README.md)。

## 2026-12-24 JST　二費用配分の弦境界

2件の個別対応を受領。限定412件中231件、残181件。統一研究19〜29の合計136件。[統合記録](replay-updates/20261224-unification-29/README.md)。

## 2026-12-24 JST　依存関係の閉包・連続休止・期限

8件の個別対応を受領。限定412件中229件、残183件。統一研究19〜28の合計134件。[統合記録](replay-updates/20261224-unification-28/README.md)。

## 2026-12-24 JST　較正設計・評価分割・巡回配置

8件の個別対応を受領。限定412件中221件、残191件。等費用の周期窓と合成較正の範囲。[統合記録](replay-updates/20261224-unification-27/README.md)。

## 2026-12-24 JST　多状態の長さ・公開停止・遷移係数

10件の個別対応を受領。限定412件中213件、残199件。合成の多状態・較正・停止モデルの範囲。[統合記録](replay-updates/20261224-unification-26/README.md)。

## 2026-12-24 JST　更新過程・固定位相・観測分割

8件の個別対応を受領。限定412件中203件、残209件。観測と補完を固定した合成モデルの範囲。[統合記録](replay-updates/20261224-unification-25/README.md)。

## 2026-12-24 JST　補助情報の歪みと単位時間配置

16件の個別対応を受領。限定412件中195件、残217件。合成の離散格子、単位時間の配置、固定真偽表の範囲。[統合記録](replay-updates/20261224-unification-24/README.md)。

## 2026-12-24 JST　抽象木の開示位置と型付き受理条件

20件の個別対応を受領。限定412件中179件、残233件。合成の位置計数と型検査の範囲。[統合記録](replay-updates/20261224-unification-23/README.md)。

## 2026-12-24　統一研究22の受領

[キャッシュ期限と2ビット通知](replay-updates/20261224-unification-22/)。EX11・EX12から個別20件。限定412件中159件に対応、残253件。独立一様保有で5項目以上なら2ビット通知で平均37/32件省略が最適。元の4項目は17/16。原票は維持し、次はEX13-001。

## 2026-12-24　統一研究21の受領

[合成トライと索引符号](replay-updates/20261224-unification-21/)。EX09の8件・EX10の10件を原問別に追加。限定412件中139件に対応、残273件。固定したRLPと人工ラベル、方向別の費用境界、階乗進法での復元を照合。次はEX11-001。

## 2026-12-24　統一研究20の受領

[有限順序長での隣接補完](replay-updates/20261224-unification-20/)。EX07の10件を原問別に照合し、限定412件中121件に対応、残291件。任意の段数に対するCDF上界はLeanで確認。達成する確率表と費用最適性を手証明し、全事象LPと照合した。次はEX09-001。

## 2026-12-24　統一研究19の受領

[停止時刻・条件付き観測・合成照会](replay-updates/20261224-unification-19/)。16件の原問対応を追加。条件付き一般形6件、既知結果の系10件。限定412件中111件に対応し、残301件。EX05では最大の内部停止が支持にあるときの最小補完費用と、公開分岐での最適観測選択を検証。EX06は合成照会の機能・費用・理想検証状態。原票は維持し、次はEX07-001。

## 2026-12-24　統一研究18の再生と個別導出

[統合検算・根拠](replay-updates/20261224-unification-18/)・[受領した95件](replay-updates/20261224-unification-18/coverage-merged.tsv)・[共通側の導出](https://github.com/veygrit-sys/Ethereum-research/tree/6c98cdc9474be9a6fbc752034045caa39fea6f63/research/ex1000/unification/18)・[未対応317件](https://github.com/veygrit-sys/Ethereum-research/blob/6c98cdc9474be9a6fbc752034045caa39fea6f63/research/ex1000/unification/18/remaining.tsv)。前回までの29件を除いた383件の固定根拠を2回再生。個別追加は条件付き導出45、既知の系19、測定条件の限定2。旧判定を維持。三値の固定基準と分母4mでPearson制約の最適格子費用を2候補に絞り、計数法を比較した。EX08の2通りのバイト換算も記録。実通信・運用性能の更新なし。LW-007未完、LW-009は限定試験のまま。

## 2026-12-24　統一研究17の追加受領

[凸局所損失・Jensen–Shannon・独立検算](replay-updates/20261224-unification-17/)。等間隔の固定平均長において全Jensen–Shannon最小解がTV最小となることを、存在も含めLean13宣言で証明。元の2,025行対と拡張376,461行対を厳密算術で照合。不等間隔の負例を122行対で確認。bounded対応29、残383。今回のEX08-022追加一般化は既対応IDの深化。

## 2026-12-24　統一研究16と専門差分の受領

[検証結果・固定版](replay-updates/20261224-unification-16/)・[受領JSON](replay-updates/20261224-unification-16/receipt.json)。EX08-023の厳密順位逆転が起きる必要十分条件と最小費用をLean31宣言で証明し、元の平均4 Bを再現。保存2ブロックでの圧縮48フレームと復帰配分12,286件を再生。EX17-017の8枠証人と長期定理の検算も受領。412 boundedの対応29、残383。LW-007未完、LW-009限定。元の判定・保存版は維持。

## 2026-12-24　統一研究14の追加受領

[等間隔支持のHellinger最適解・TV最適性と不等間隔反例](replay-updates/20261224-unification-14/)：任意有限M、整数N、固定総費用で全Hellinger最小解がTV最小となること、実現・原問対応・反例をLean50宣言で証明。SAT/SMT各26、71,705列構成を独立検算。不等間隔ではTV 1/3のH最適解とTV最小1/6を確認。EX08-022は既に03で一般化済み、旧1000問と残387は不変。新規の実通信・費用測定なし。並行の別研究は未受領なら独立照合へ。保存版・初版論文保持。

## 2026-12-24　統一研究13の追加受領

[任意等間隔支持のTV全範囲・原問との双方向橋](replay-updates/20261224-unification-13/)：3列以上の必要十分、2列パリティ、単列退化をLean41宣言で形式化。SAT/SMT各325、376,460行対を検算。既に11で対応したEX08-021の拡張なので残387と旧判定不変。保存版・論文初版保持、理論追補候補。

## 2026-12-24　統一研究12の追加受領

[情報幾何学・平方根距離の厳密比較](replay-updates/20261224-unification-12/)：EX08-025の独立再現と一般終了保証。Lean12宣言、SAT16・SMT24、180,554比較。40bit固定区間の破綻条件を確認し適応精度で厳密判定（合成で速度・割当メモリは悪化）。一般化・対応未完387件。旧判定・保存版・論文不変。

## 2026-12-24　統一研究11の追加受領

[情報幾何学・固定費用でのTV全範囲](replay-updates/20261224-unification-11/)：EX08-021の必要十分条件と達成構成を一般整数Nについて形式化。Lean15宣言、SAT/SMT各315、256,794行対を独立検算。元26B例と非等間隔長さの負例も確認。一般化・対応未完388件、元判定・保存版・論文不変。

## 2026-12-24　統一研究10の追加受領

[平均期限の一般形と差分監査](replay-updates/20261224-unification-10/)：EX22-011の有限同時分布・全順序の期待値と原問を接続。7宣言、SAT/SMT各10、13,968順序。独立性なしで平均は一致するが成功率は相関に依存。一般化・対応未完389件、旧判定・保存版・論文不変。

## 2026-12-24　統一研究09の追加受領

[最良費用分布と差分監査](replay-updates/20261224-unification-09/)：EX35-016で全長の吸収化等価と同一基準を形式化。9宣言、SAT/SMT各19、157短条件の独立列挙。固定8手と冷却16手の二指標で優劣が逆転。一般化・対応未完390件、元判定と保存版・論文不変。

## 2026-12-24　統一研究08の追加受領

[離散受理率の検証・差分監査](replay-updates/20261224-unification-08/)：EX35-020の整数比較と理想確率の一致条件を区別。16宣言、SAT40、SMT9、原seed全経路64。元の16手数値を維持し、20bit超の指数で破綻する例と補正を確認。合成検査器比較のみ。一般化・対応未完391件。下の06/07以前の受領、保存版、原票、論文を保持。

## 2026-12-24　統一研究03形式化・05～07の差分受領

[差分監査・一般形・実装比較](replay-updates/20261224-unification-06-07/) ・ [25固定ファイル](replay-updates/20261224-unification-06-07/pins.tsv) ・ [受領証拠](replay-updates/20261224-unification-06-07/receipt.json)

EX17-017の全長Bellman最適性の形式化と、EX22-015の独立非負整数所要時間・期限残量DPの一般形を追加。50宣言の公理監査、SAT71、SMT12。EX08-022・EX17-020の受領再生も成功（新規加算なし）。元の1000問判定不変。392件は一般化・対応未完の索引数。保存版3入力不変、追加は合成検査器のみ。LW-007未完、LW-009限定、論文再発行なし。次はEX35-020。

## 2026-12-24　統一研究04

[一般定理・実装比較・再現手順](replay-updates/20261224-unification-04/) ・ [68ファイルの固定先](replay-updates/20261224-unification-04/pins.tsv) ・ [一括検査結果](replay-updates/20261224-unification-04/results.txt)

重点17件中16件に条件付きの一般形を記録。計時1件は別に誤差モデルを検証。未知の要求率に対する整数1個の送信規則、2ブロックのキャッシュ選択、容量付き負荷配分を比較した。全640条件の再生に成功。圧縮後に悪化する条件と再計算時の費用も報告した。従来のEX判定は不変。LW-007未完、LW-009限定。

## EX1000 成果還元と一般化・統一研究への引継ぎ（2026-12-24 JST）
[共通成果と17重点候補](https://github.com/veygrit-sys/Ethereum-research/blob/2ab0d59bcb00b7cb42346b4e05bc2abc2184fb30/research/ex1000/handoff-20261224.md)（blob 26832faf9a6aa813b244ec8b49fbb4fb8d31e346）。専門側の原本・実装は保持し、以下の還元索引を固定する。

| 担当 | 判定済原問 | 実装接続の候補・固定索引 |
|---|---:|---|
| 反復照会のプライバシー | 325 | [観測精密化・費用・因果性／LW-003・005](https://github.com/veygrit-sys/Ethereum-Query-Privacy/blob/9101187db36861f07edb7a155dd05e0662faa88c/reports/06-20261223/ex1000-handoff-20261224.md) |
| 状態証明圧縮 | 275 | [符号化境界とキャッシュ／LW-001・004・007](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/blob/43c5df83c478cee4908439c1f191f12ebe9003ea/research/ex1000/handoff-20261224.md) |
| ウォレット復帰 | 325 | [根・版・復帰と費用／LW-002・006・007](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/blob/a3a8eff25676b35c9e085ae767cf94fbb354d61d/research/ex1000/handoff-20261224.md) |
| 共通理論 | 75 | [一般化・統一・新規性／LW-006・008](https://github.com/veygrit-sys/Ethereum-research/blob/2ab0d59bcb00b7cb42346b4e05bc2abc2184fb30/research/ex1000/handoff-20261224.md) |

各専門の固定コミットとmainの索引blob一致を確認。既存の固定sourcesと入力を維持し、オフライン統合回帰を再実行：984ピン一致、圧縮14、復帰6（模擬検証器）、有理数1356、96パラメータ対。共通側の最終監査でP1の現行原本257blob、P0/P1残0。再生のみで新規標本・新規EX判定は0。sources.json/verification_latest.json/feedback.jsonは元の受入と測定範囲を変更しない。文書索引は上記の固定リンクで別管理。LW-007未完、LW-009限定。実装との同値、人手による新規性評価、外部査読は未確認。P2の新規作成は見送り、一般定理化・理論統一・新規性評価を先に扱う。日英論文は実質的な結論変更が生じた場合のみ改訂する。

## P1 2026-12-24 08:48 JST 最終監査
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/1496d845beb3ad142cd67593ebb9ad49ba611cc8/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/1496d845beb3ad142cd67593ebb9ad49ba611cc8/research/ex1000/p1/run-0750.md)
P0残0、P1残0。P1の550件は証明222・限定223・反証105。全1000件で証明397・限定412・反証191。個別モデルの判定。実装や新規性の保証は含まない。
[最終集計](https://github.com/veygrit-sys/Ethereum-research/blob/1496d845beb3ad142cd67593ebb9ad49ba611cc8/research/ex1000/p1/finish-0750.json)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
論文初版の実測・仮定は維持。新しい合成例は初版の主要値を置き換えず、新標本・基準変更なし。試験用符号器の修正は初版と異なるコード。日英PDFの再発行なし。LW-007は未完、LW-009は限定。
## P1 2026-12-24 08:43 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/a945a995e62f315d90f892c981f6aaa85153f2a5/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/a945a995e62f315d90f892c981f6aaa85153f2a5/research/ex1000/p1/run-0750.md)
P0残0、P1残25。直前425問に証明10、限定10、反証5を追加。合成モデルのみ。
[到達と配置](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/06ed73d8bf7a2855bc2f74be8bc5e0f9b78d7846)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:41 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/fc5801edac4865736bec9b7d2a0f7f3f2bd82527/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/fc5801edac4865736bec9b7d2a0f7f3f2bd82527/research/ex1000/p1/run-0750.md)
P0残0、P1残50。直前405問に証明7、限定9、反証4を追加。合成モデルのみ。
[探索品質](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/722064130a5677e1f90c2d172f0d5609fd8f5b3f)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:39 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/efae3bdf2a6af179a9005a5b174aeb00ad3750b9/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/efae3bdf2a6af179a9005a5b174aeb00ad3750b9/research/ex1000/p1/run-0750.md)
P0残0、P1残70。直前365問に証明16、限定16、反証8を追加。合成モデルのみ。
[自己修復と費用](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/0f73487f56f6d1f07858c229546fe6081e53c327)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:36 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/19cad74d9b52043ffe94147ebcda3a0262c1ef54/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/19cad74d9b52043ffe94147ebcda3a0262c1ef54/research/ex1000/p1/run-0750.md)
P0残0、P1残110。直前335問に証明11、限定13、反証6を追加。合成モデルのみ。
[再開と資源](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/cdc51c6da8da53f275bfafedbb1da6fdf31400d4)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:34 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/fdb60600e9985c63a1ece64173d13fcac3b512b5/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/fdb60600e9985c63a1ece64173d13fcac3b512b5/research/ex1000/p1/run-0750.md)
P0残0、P1残140。直前310問に証明10、限定10、反証5を追加。合成モデルのみ。
[分散キャッシュ](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/5659503ef336249238f4407d6ac6b41d5d5f17f7)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:32 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/b992f6651b2795176b3485a08d9a696cd88ae8ff/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/b992f6651b2795176b3485a08d9a696cd88ae8ff/research/ex1000/p1/run-0750.md)
P0残0、P1残165。直前285問に証明10、限定10、反証5を追加。合成モデルのみ。
[模擬応答](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/e1ca10b36a39a993bc1ffd7daad7032eae907805)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:29 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/096748ebd96205568ba499e093a5887f172e7844/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/096748ebd96205568ba499e093a5887f172e7844/research/ex1000/p1/run-0750.md)
P0残0、P1残190。直前260問に証明10、限定10、反証5を追加。合成モデルのみ。
[復帰状態と時間](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/18f11eb7c1f398c0d83672c1286f59ff09bd0a63)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:27 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/8682c98f52bba9f581d5502d8cd7d4766a53529d/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/8682c98f52bba9f581d5502d8cd7d4766a53529d/research/ex1000/p1/run-0750.md)
P0残0、P1残215。直前225問に証明14、限定14、反証7を追加。合成モデルのみ。
[復旧と応答](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/dbead3ad96e1699c3fe5c72bab55921f3dbce580)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:24 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/1083c37e308592d2d36431d9eaefb45335a631d3/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/1083c37e308592d2d36431d9eaefb45335a631d3/research/ex1000/p1/run-0750.md)
P0残0、P1残250。直前210問に証明6、限定6、反証3を追加。合成モデルのみ。
[多目的配分](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/eeb8e8b3f145b30fc4e543ca34fb9f6433d4e786)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:22 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/52b695cd7aa1474b223354ed7c53ed67c3fb5d05/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/52b695cd7aa1474b223354ed7c53ed67c3fb5d05/research/ex1000/p1/run-0750.md)
P0残0、P1残265。直前185問に証明10、限定10、反証5を追加。合成モデルのみ。
[抽象木と型](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/3e475ad304b142a395422561da7ecc0190593cb5)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:20 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/1decbcc58ce52d1ee6fdb8708694389ea46a8e0d/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/1decbcc58ce52d1ee6fdb8708694389ea46a8e0d/research/ex1000/p1/run-0750.md)
P0残0、P1残290。直前160問に証明10、限定10、反証5を追加。合成モデルのみ。
[模擬入出力](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/bd711931c820c68caf63d1a5b852a66e20e53bc5)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:18 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/5cda324de91d7eb5346f02d5fd9b811c76d518fc/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/5cda324de91d7eb5346f02d5fd9b811c76d518fc/research/ex1000/p1/run-0750.md)
P0残0、P1残315。直前140問に証明8、限定8、反証4を追加。合成モデルのみ。
[通知と保有状態](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/775e9348786edb4c9aa8c06e3ec2b16c83d297bc)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:15 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/4bbb8683d420a10697823c71e9944ad700d4a599/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/4bbb8683d420a10697823c71e9944ad700d4a599/research/ex1000/p1/run-0750.md)
P0残0、P1残335。直前115問に証明10、限定10、反証5を追加。合成モデルのみ。
[辞書と時点](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/e6a38a264098676ec7e4605b98044a111acc28d3)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:13 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/c7c3df55d16f3edd244fd2f484aa9712aa422f4b/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/c7c3df55d16f3edd244fd2f484aa9712aa422f4b/research/ex1000/p1/run-0750.md)
P0残0、P1残360。直前100問に証明6、限定6、反証3を追加。合成モデルのみ。
[長さ・表・正準性](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/84f04f6c5f7bdd59adc0390edf6966848aeacf67)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:10 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/5cebf449e5b6509c93c493afcd9c35ca684b1527/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/5cebf449e5b6509c93c493afcd9c35ca684b1527/research/ex1000/p1/run-0750.md)
P0残0、P1残375。直前75問に証明10、限定11、反証4を追加。合成モデルのみ。
[RLPと共有費](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/49b6b5021b9227188ff4c75eea1ae30d640b3262)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:06 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/8ce1f63ca5dfaae70dea900888d611311723dafe/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/8ce1f63ca5dfaae70dea900888d611311723dafe/research/ex1000/p1/run-0750.md)
P0残0、P1残400。直前60問に証明6、限定6、反証3を追加。合成モデルのみ。
[復元・メモリ・判定順](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/fa9b9bb63faec870a42cc254c0ae71dcb81f88ae)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:04 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/3a7ea2227a99628a768ad8daa888404cb891d6a0/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/3a7ea2227a99628a768ad8daa888404cb891d6a0/research/ex1000/p1/run-0750.md)
P0残0、P1残415。直前50問に証明4、限定4、反証2を追加。合成モデルのみ。
[優先度と辞書](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/ff22cbe41557700b8d457076226ec53a8beeb270)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 08:00 JST 続行分
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/940985d266292beae3b38e058f08de2b8c2a34ff/research/ex1000/progress.tsv) · [累積判定](https://github.com/veygrit-sys/Ethereum-research/blob/940985d266292beae3b38e058f08de2b8c2a34ff/research/ex1000/p1/run-0750.md)
P0残0、P1残425。直前35問に証明6、限定6、反証3を追加。合成モデルのみ。
[先頭ヒント](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/c5cba8d7c0cbf98c2cd454c78adb68488983c00e) · [誤予測と起動](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/ffb8e2cdb59f2937fc083c3a34b940368426ab52)。保存版の入力・実装差分なし。[差分一覧](replay-updates/20261224-0750.json)
## P1 2026-12-24 07:50 JST
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/11467d07453e685a2e519d3fd30052402195f173/research/ex1000/progress.tsv) · [個別受領の概要](https://github.com/veygrit-sys/Ethereum-research/blob/11467d07453e685a2e519d3fd30052402195f173/research/ex1000/p1/run-0750.md)
P0残0、P1残440。証明14、限定15、反証6。7合成モデル。実装・新規性未確認。
[被覆](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/0a82c28e849685c514edd6c0fb517795896abf39) · [丸め](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/8d9f8d7ada4e14cbfd07c1de575cb222c841c244) · [復旧](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/050baca35448b0b50cb70651769bf064ef0ea445) · [再送](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/2a38261d960651532e9dfde4de147ab9d9c165be)

### 保存版の初回照合
[比較基準](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee258937a329f34f87f29e61ce2ce929da89c5f7/docs/replay-20261224.md) · [差分記録](replay-updates/20261224-0750.json)
3入力のblobと結果全体が一致。LW-007未完。保存値142件中、信頼済み確定を仮定した71件は読取可、71件は保留。独立合意・実中断時の永続性は未検査。LW-009はキャッシュ既知で本文長だけを見る限定試験。512+128再生は追加標本0。保存版は変更・マージなし。
以下は過去の記録。
## P1 2026-12-24 07:17 JST
[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/6de72309a297844a3ee2a037ef30e43674bbdbef/research/ex1000/progress.tsv) · [受領と再生コード](https://github.com/veygrit-sys/Ethereum-research/tree/6de72309a297844a3ee2a037ef30e43674bbdbef/research/ex1000/p1)
P0残0、P1残475。証明13、限定11、反証6。EX10-014は初回部分から更新し一度だけ集計。合成モデル限定。
[圧縮](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/ca6f953fbf6063671da51ae34cd7ede9c216bba0) · [順位証明](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/d6677069812ef248033ec654222054f3f634e978)。順位付けの存在と具体的な辞書順実装の同値性は区別。
[復帰](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/cba4e9b72d727de2299b473539d4028d14dfa962) 取得と検証の時刻を分離。独立性・検証枠・容量に依存。
以下は過去の記録。
## P1 2026-12-24 07:06 JST
[受領](https://github.com/veygrit-sys/Ethereum-research/blob/7766e0a2c2f10ea7e72176ca68b5908bef35483e/research/ex1000/p1/receipt-0706.json) · [台帳](https://github.com/veygrit-sys/Ethereum-research/blob/7766e0a2c2f10ea7e72176ca68b5908bef35483e/research/ex1000/progress.tsv)
P0残0、P1残505。証明9、限定10、反証1を追加。4合成モデル。実装・独自性未確認。
[輸送](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/9ca2d17e80bd408e023e607e04d7552e3c5d572a) 整数と連続で最小3。禁止1〜2辺の45条件は全て可行。許可費0、禁止は正の罰則。
[復帰](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/e3875e434efe1869d471f94a7824194ba50162c2) 非負整数二次作用。端点0,0で4から11に上昇。容量指定下で5を達成。
以下は過去の記録。
## P1 2026-12-24 06:57 JST
[受領](https://github.com/veygrit-sys/Ethereum-research/blob/008853d078c857e81a5a5fb4c1cc0530049334ae/research/ex1000/p1/receipt-0657.json) · [台帳](https://github.com/veygrit-sys/Ethereum-research/blob/008853d078c857e81a5a5fb4c1cc0530049334ae/research/ex1000/progress.tsv)
P0残0、P1残525。証明6、限定6、反証3を追加。3合成モデル。実装・独自性未確認。
[圧縮](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/397161779d605776cc7329e685f3a21482d2c906) 重み4と16/3で切替。先払12なら完了3回で同率。丸め・中断に注意。
[復帰](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/a750bdc1344300e15a26c761cb223b3332926979) 自由端点・5時点の最小作用5、端点条件変更は別途検査。
以下は過去の記録。
## P1 初回受入 2026-12-24 06:50 JST
[受領記録](https://github.com/veygrit-sys/Ethereum-research/blob/dd7da29bd90cf278e9dbacb51648ab306ea1e57a/research/ex1000/p1/receipt-0650.json) · [台帳](https://github.com/veygrit-sys/Ethereum-research/blob/dd7da29bd90cf278e9dbacb51648ab306ea1e57a/research/ex1000/progress.tsv)
P0残0、P1残540。証明5、限定3、反証2。合成2モデル、10個別判定。既存の共通証明を新規定理として加算しない。
[交換操作](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/commit/96ae1ace3e835500df47b472b1f4c65069a46a52) は毎手で3要素を保つ場合に限る。
[復帰時間](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/commit/e55cdc4d52e74d648921cf45773da15fefb9ab1e) は独立公平試行と固定2枠、4枠目を含む。実機・外部査読・新規性は未確認。
以下は過去の記録。

## 反復照会のプライバシー　2026-12-24 04:50枠
[研究台帳と各専門証拠](https://github.com/veygrit-sys/Ethereum-research/blob/69616a29567a48d502f9bf4023776b409aa6b084/research/ex1000/runs/2026-12-24-0450.md) · [中核ごとの残数](https://github.com/veygrit-sys/Ethereum-research/blob/69616a29567a48d502f9bf4023776b409aa6b084/research/ex1000/aggregation/status.json) · [先行研究対応](https://github.com/veygrit-sys/Ethereum-research/blob/69616a29567a48d502f9bf4023776b409aa6b084/research/ex1000/prior450/mapping.tsv) · [統合回帰](verification_latest.json)

P0の450問中449受入、今回の新規200件（証明99、有限53、反証48）。P0残1、全体551。唯一の未完はEX08-014の対数から有理区間への形式化。新規10パッケージをSHA256・公理・算術・SAT/SMTで再生。663ピン、圧縮14、復帰6、統合の有理計算1356を再確認。全て固定合成条件、実装・査読・論文での優先権は未確認。残るEX08-014の[有理区間と条件付き形式証明](https://github.com/veygrit-sys/Ethereum-Query-Privacy/commit/c84c5f5c4e442cbe4fbd038ffb7ee137403ce54d)を再生。固定依存1077のうち729構築したが、対数の実数接続は未完。この追加と台帳の最新更新を含め675ピンを回帰照合し、先行研究・集約・派生の3対応表で全450 IDの最新状態が一致。以下の記録は各時点の履歴。


## 反復照会のプライバシー　03:50枠の終了時点（04:46 JST）
[研究履歴・固定証拠](https://github.com/veygrit-sys/Ethereum-research/blob/cc407766d4d8ad36f76691b251b6842b4911a36a/research/ex1000/runs/2026-12-24-0350.md) · [中核別残数](https://github.com/veygrit-sys/Ethereum-research/blob/cc407766d4d8ad36f76691b251b6842b4911a36a/research/ex1000/aggregation/status.json) · [文献対応](https://github.com/veygrit-sys/Ethereum-research/blob/cc407766d4d8ad36f76691b251b6842b4911a36a/research/ex1000/prior450/mapping.tsv) · [統合回帰](verification_latest.json)

最新の正本は原問450中249受入、未完201（未処理200、EX08-014部分1）。全体残751。今回197着手、196受入（証明66・有限94・反証36）。新しい独立定理や論文数として扱わない。直近の[情報幾何](https://github.com/veygrit-sys/Ethereum-Query-Privacy/commit/53dd507efbf734d2140c154f1cdda9b309f2e98e)と[非Markov更新](https://github.com/veygrit-sys/Ethereum-Query-Privacy/commit/bbfa755e806f915b1dccf0779f526975f2702cfe)はSHA256、Lean、独立計算、SAT/SMTをそれぞれ7.622・7.146秒で再生。全13パッケージの採用版は公理監査119宣言。negative.logとbadpack.logは意図して棄却した試験で、probe.logは未構築対数モジュール。各結果の適用範囲は専門側参照。

統合verify.pyは1.331秒、355ピン全件、圧縮14・復帰6・有理計算1356。旧一枠のsolver_checksは今回の追加検証に含めない。focus56の固定pareto.py再生も成功。三つの対応表と台帳の全450状態一致、同一路径の混在0。外部査読・実装・優先権は未確認。以下は以前の記録。


Latest main commits observed before this integration refresh are pinned in [sources.json](sources.json). The previous snapshot is preserved in Git history.

| Report | Source evidence and bounds |
|---|---|
| 1, 5 | Compression README, Report 5 and actual proof codec. Synthetic codec tests pass; real MPT generalization remains open. |
| 2, 7 | Recovery README, Report 7 and recovery implementation. Synthetic policy tests pass with a mock verifier; integrated proof/consensus and planner equivalence remain open. |
| 4 | Submission ProofMap; paper/model assumptions retain their original scope. |
| 6 (P0) | Supplement 5 ProofMap and README report 284 audited Lean declarations, including helpers and examples, up 59 from revision 4 (225). This is upstream recorded evidence, not a local re-build; the full causal LP, path-to-model interpretations and runtime equivalence still have residual paper arguments. |
| EX1000 | 5 distinct decisions (3 proved, 1 bounded, 1 refuted), 4 packages. Remaining 445/450 P0 and 995/1000 overall. |

## Integration replay

[Latest verification](verification_latest.json) records 25 verified upstream Git blobs, the original 96 exact-model conditions, 14 codec and 6 wallet policy cases, and an exact replay of all 1,356 rational checks for EX03-001/002. The progress count is reconstructed from the pinned canonical topics and progress records. No 3,000/4,000-question body is vendored.

Independent [SAT/SMT checks](ex_solver_checks.json) and [source](../integration/ex_checks.py) extend the restricted one-slot observation model. Let X be binary, 0<p<1, required request bytes 32 when X=1; for X=0 let masses q0,q16,q32 be nonnegative with sum 1. Then conditional TV=1−q32, hence q32≥1−ε. The expected body is 32p+(1−p)(16q16+32q32) ≥ 32[p+(1−p)(1−ε)]. Equality is attained for every admissible p,ε by q32=1−ε,q0=ε,q16=0. For p<1 positive q16 makes the inequality strict. This restricted extension makes an intermediate dummy length unnecessary at the optimum; the SMT query checks strict improvement is impossible and an equality witness exists, plus the impossibility of a positive middle length at optimum. The SAT check uses equal-weight finite seeds of sizes 4 and 8, with independent lower/upper cardinality encodings (28 SAT queries). No new EX task is counted as resolved in this refresh. Lean was unavailable in this environment; no new formal proof was compiled.

This is not a production wallet, full traffic privacy proof, mathematical priority claim or external referee report. Run the exact specialist verification harnesses separately before claiming their current audit has been reproduced. Page and every research run should report local Lean/SAT/SMT statuses separately, retain missing tooling as not executed, and link to the source record.


## Subsequent 2026-12-23 environment replay

The earlier Lean-unavailable snapshot above is historical. [Executed results](verification-env/environment-result.json) record Lean 4.30.0 and pinned Mathlib, all 34 specialist proof modules and 284 audited declarations reproduced byte-for-byte from 36 verified upstream blobs, four new formalizations of the existing restricted one-slot result, 28 CaDiCaL/SymPy SAT checks with finite cross-check and three Z3 SMT checks. A second offline rebuild reproduced the artifact manifest and passed the lightweight gate. The full numerical audit was not rerun; no new EX task is counted as solved. See [scope and instructions](verification-env/README.md).


## 2026-12-24 EX01-007 integration receipt

[EX01-007 receipt](ex1000-ex01-007.md) pins the specialist result at [Ethereum-Query-Privacy commit 1df341e5b680fb63142b645567fad978a63ff931](https://github.com/veygrit-sys/Ethereum-Query-Privacy/commit/1df341e5b680fb63142b645567fad978a63ff931). In the declared uniform two-slot 0/32/64-byte model, both the total observer and ordered-vector observer have exact expected-body frontier `64-32*epsilon` bytes under maximum pairwise conditional-TV budget `epsilon`. This does not make total-only privacy equivalent to ordered-vector privacy, and does not cover timing, ACKs, headers, repeated sessions or implementation refinement. The integration regression passed with no specialist code vendored.

## EX01-008

2026-12-24 01:19 JST. [Specialist evidence](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/61b669df942e223ebf1ff0c6d147b7917bd58443/reports/06-20261223/ex1000/ex01-008/) and [canonical ledger](https://github.com/veygrit-sys/Ethereum-research/blob/baea0829cb108385cf161a6b50620d14d9344c69/research/ex1000/progress.tsv). LW-003 and LW-005 retain their prior status. Under uniform four-input mandatory service a mixed row separates total and ordered TV at 64 B (0 vs 1/2). With support restricted to 01 and 10, the optimal cost gap is 32(1−ε) bytes. See the specialist proof for grid assumptions. Lean covers four component statements. No timing, ACK, deployment or novelty claim.

The earlier lock used two incompatible versions of progress.tsv. This refresh updates ex_progress and ex_receipts in place. verify.py rejects conflicting same-path pins (mutation rejected). Running verify.py --solvers --snapshot-root on the refreshed snapshot verified 25 blobs and reproduced the ledger counts, 1356 rational cases, 96 model pairs and 14 codec / 6 mock recovery cases. [Separate Lean gate](https://github.com/veygrit-sys/Ethereum-Query-Privacy/blob/61b669df942e223ebf1ff0c6d147b7917bd58443/reports/06-20261223/ex1000/ex01-008/gate.json).

## 2026-12-24 01:26 JST · repeated query privacy

[56-item register and partial receipt](https://github.com/veygrit-sys/Ethereum-research/tree/606ee579e1132dec62cb062a4509fdc8c0f41b4b/research/ex1000/focus56) · [ledger](https://github.com/veygrit-sys/Ethereum-research/blob/606ee579e1132dec62cb062a4509fdc8c0f41b4b/research/ex1000/progress.tsv) · [Lean and gate](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/803a29885175f0d98ff3342954b200ae82937272/reports/06-20261223/focus56) · [pilot replay](focus56/result.json).

EX01-009 partial. No new closed IDs. Ordered or total bytes only, no timing or ACK claim. The latest snapshot supersedes the previous 25-pin count with 37 verified blobs. The separate check.py run covers the binary policy LP, bounded RUP checker and SAT/SMT controls only. Remaining gaps include the observation map, full witness and offline TLC/PRISM/Isabelle runs.

## 2026-12-24 JST · P0 mathematical grouping
[42 core research questions · 12 candidate shared lemmas](https://github.com/veygrit-sys/Ethereum-research/tree/1f00c21ce482f8f83f92936930466bcfe26bac92/research/ex1000/aggregation).
All 450 original P0 IDs retained, 445 remaining, 90 models. Four registry negative tests passed (duplicate assignment, cycle, missing bridge, source-row change). No new theorem or EX1000 decision. The latest offline regression verifies 46 pinned blobs; 9 additional pins are research organization artifacts. Prior 37-pin results are preserved in history. Candidate dependency/bridge relationships are not proved mathematical equivalences. Keep LW acceptance and all individual solver/proof obligations.

## 2026-12-24 JST · mathematical reduction
[24 topics and 12 common lemma candidates](https://github.com/veygrit-sys/Ethereum-research/tree/d09d142fa762511be84b715d79247b8d0f53315b/research/ex1000/reduction). [Verified support reduction](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/5700e031baba189331348b17bfb2516ee026fcfe/reports/06-20261223/reduction/slot1). EX01-004 formal only: 0/16/32→0/32 preserves TV and does not increase cost, optimum 32−24e, 7 audited Lean declarations, 153 rational rows, 17 budgets, SAT2 SMT4. No further original-role credit; no full observer equivalence. P0 remaining 444; overall 994. Offline regression reconciles 60 pinned blobs. Keep prior LW acceptance constraints.

## 2026-12-24 01:50 JST · EX01-009 completed
[Complete finite two-slot frontier](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/d6d23c6e511dd910fa2c4269a3882d765d365d07/reports/06-20261223/ex1000/ex01-009) · [canonical ledger](https://github.com/veygrit-sys/Ethereum-research/blob/31d4e6cc13df630f94c12e9a66645c82d5b34e1a/research/ex1000/progress.tsv) · [scoped KPI and receipt](https://github.com/veygrit-sys/Ethereum-research/blob/31d4e6cc13df630f94c12e9a66645c82d5b34e1a/research/ex1000/focus56/run-20261224-0150.json). 
For uniform four secret states, 9 vector outputs with per-slot mandatory bytes and 5 possible total lengths, exact optimum body cost 64−32e for each observer, for all real e∈[0,1]. Lean 23 declarations (no unapproved axioms), rational 2,025 pairs / 64,800 projected event checks / 17 budgets, deterministic SAT2, SMT30 UNSAT. Replayed exact stored specialist result and proof again from fetched snapshot; regression verified 69 pins, 14 codec/6 mock recovery cases. P0 444→443, overall 994→993; only EX01-009 formal role credited. LW-003/005 acceptance remains open beyond finite body length (timing/ACK and implementation). 24 representative topics and 12 candidate shared lemmas unchanged. External review and novelty pending.

## 2026-12-24 02:35 JST · finite scalar frontier and common-output feasibility
[Specialist evidence](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/563081860f6f5cd11ae0b743ab6e698667d8de2a/reports/06-20261223/ex1000/core-t01-t03-20261224-0235/) · [canonical progress](https://github.com/veygrit-sys/Ethereum-research/blob/1ad42f666763b73250e2aac66c962bab6c5a2e75/research/ex1000/progress.tsv) · [run record](https://github.com/veygrit-sys/Ethereum-research/blob/1ad42f666763b73250e2aac66c962bab6c5a2e75/research/ex1000/runs/2026-12-24-0235-core.md).
New two formal IDs EX01-014 and EX02-004, two bounded baseline IDs EX01-011 and EX02-001. P0 443→439, overall 993→989; 24 representative themes/12 candidate lemmas remain. General finite scalar optimum (1−e)M+e E[b] under upward feasible cost and common maximum output, and perfect common law iff finite supports intersect. 32/48B equiprobable optimum 48−8e; deadline 2, arrivals 0/1/2 and lengths16/32, unique joint common output (2,32). Lean 30 declarations, mutation rejected, 18,876 scalar pairs / 190 finite kernels / 5,832 schedules, SAT 1 SAT + 2 UNSAT (5 checked LRAT steps), SMT 1 SAT + 7 UNSAT. No generalization to causal schedules, repeated or ACK observation, no full core family closure. Existing LW acceptance unchanged, no duplicate results, external review/novelty pending.

[Integration replay receipt](core-t01-t03-20261224-0235.json): 79 source blobs verified, 14 codec/6 mock recovery cases; fixed focus56 adapter replay passed; eight specialist SHA256 checks passed, pinned Lean log and exact/SAT/SMT result reproduced byte-for-byte. Canonical queue 439 P0/989 total remaining. No independent external review.

## 2026-12-24 02:50 JST · T04 finite retry privacy
[Specialist proof and replay](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/e04a39000d5b6ece256359c57b042d313aefafb0/reports/06-20261223/ex1000/t04-retry-20261224-0250/) · [canonical progress](https://github.com/veygrit-sys/Ethereum-research/blob/c6d13fda6540b4fef7183f90156de5c236b871de/research/ex1000/progress.tsv) · [scoped run](https://github.com/veygrit-sys/Ethereum-research/blob/c6d13fda6540b4fef7183f90156de5c236b871de/research/ex1000/runs/2026-12-24-0250-retry.md). 
Finite independent failures shared by secrets, max two retries, 32/16B real/dummy: first-only padding leaks sequence TV1/4, total TV3/16, completion TV0. Full padding yields perfect modeled joint privacy with minimum expected 42B per secret, vs first-only 42/37B (nonprivate). General finite retry count/expectation and trace mapping proved, 39 Lean declarations (helpers included) audited, intentional mutation rejected. Exact independent law comparisons360/formula checks72, 8 policies; SAT2 SAT+2 UNSAT, restricted LRAT2 steps; SMT2 SAT+4 UNSAT. Two proved EX IDs, two bounded, one refuted, one evidence package. P0 439→434, overall989→984; full T04 and other families remain open. Unequal or correlated failure breaks assumptions; no implementation/real timing/ACK-dependent extension and no external review. LW-003/005 acceptance unchanged.

[Integration replay receipt](t04-retry-20261224-0250.json): 88 verified source blobs, 14 codec/6 mock recovery cases, focus56 fixed adapter passed; 7 package SHA256 checks and pinned Lean log (same basename) + exact/SAT/SMT result reproduced byte-for-byte. Canonical P0 434 / 984 total outstanding. No new LW acceptance or independent external review.

## 2026-12-24 03:16 JST sequential baseline pilot
[Ten synthetic controls](https://github.com/veygrit-sys/Ethereum-Query-Privacy/blob/f0c8b180521091d4c41b3d20f0c7ee39de89d1ba/reports/06-20261223/ex1000/controls-20261224-0316/README.md) and [ledger](https://github.com/veygrit-sys/Ethereum-research/blob/59cecfaad868fd7893b7cc868f8838c22e8dbbff/research/ex1000/runs/2026-12-24-0316-controls.md). P0 434 → 424, total 984 → 974, level 2 remaining 75. One package, ten bounded IDs. K04 3/3 pinned replays matched exactly (enumeration, solver checks, Lean arithmetic logs), ten hashes passed. Regression verified 100 source blobs, 14 codec and 6 mock recovery cases. SAT limited to projected bits, SMT to integer bounds, Lean to four arithmetic checks. No global formalization, implementation or novelty claims. No change to LW acceptance.

## 2026-12-24 03:23 JST manual sequential controls
[Scope and results](https://github.com/veygrit-sys/Ethereum-Query-Privacy/blob/46d8f733631dd3afe348c71b9a3c83f3670db09b/reports/06-20261223/ex1000/baselines-20261224-0323/README.md) and [ledger](https://github.com/veygrit-sys/Ethereum-research/blob/fea29260706ef76b0e2f32f180198ac291721399/research/ex1000/runs/2026-12-24-0323-controls.md). P0 424 → 412, whole 974 → 962, level 2 remaining 63. One package, twelve bounded IDs. K04 3/3 pinned replays matched (exact, solver and Lean logs), ten hashes passed. Regression 112 source blobs, 14 codec and 6 mock recovery cases. SAT and SMT cover window and chain examples only, Lean covers four arithmetic checks. No change to LW acceptance, no external validation.

## 2026-12-24 03:30 JST — Repeated query privacy

[Ledger](https://github.com/veygrit-sys/Ethereum-research/blob/8d8d2ea891b7dfe59a369737f8606e6c31e26233/research/ex1000/runs/2026-12-24-0330-controls.md) · [Evidence](https://github.com/veygrit-sys/Ethereum-Query-Privacy/blob/c073b71e724161c9608c820a60229db3a24b804a/reports/06-20261223/ex1000/controls-20261224-0330/README.md)

15 finite controls accepted. P0 remaining 412 → 397 of 450, overall 962 → 947. Verified 124 blobs and all 10 SHA256 entries. Pinned arithmetic, solver and Lean outputs matched byte for byte (3/3). Synthetic inputs, limited arithmetic lemmas. No production validation or general proof inferred.

## 2026-12-24 JST 03:50 · 反復照会のプライバシー

[台帳](https://github.com/veygrit-sys/Ethereum-research/blob/8b7d61d1555b22f26025247cafe936a43e5783cb/research/ex1000/runs/2026-12-24-0350.md) / [隣接制約](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/20a3f6797048bdb83feee7dca45fc33c43bc01c1/reports/06-20261223/ex1000/ternary-20261224-0350) / [ゲート](https://github.com/veygrit-sys/Ethereum-Query-Privacy/blob/92a789d19289e004db9b26e1cbe35171579c1a6a/reports/06-20261223/ex1000/finite-20261224-0350/gate.json)

P0 397→345、全体947→895。52件（有限49、証明2、反証1）。168 blobと5パッケージのハッシュ、厳密算術、両Leanログ、2ソルバー出力を再取得したピンと照合。圧縮14、復帰6。検査対象は合成例と上向き3長の隣接制約。実装検証、外部査読、全体の新規性は未確認。

### 04:12 JST 中間受領
[82件の台帳](https://github.com/veygrit-sys/Ethereum-research/blob/5e3d790c8b202a0cf8986f96fa0229c82b9dac8f/research/ex1000/runs/2026-12-24-0350.md)。P0残315、全体865。長さ・時刻の追加2パッケージはSHA256とcheck.shで再現。更新時の新規ピンID重複は保存前に検出し固有名に修正、230件の照合と圧縮14・復帰6を再通過。観測用ACKの変更は合成モデルのみ。

### 04:24 JST 中間受領
[121件の台帳](https://github.com/veygrit-sys/Ethereum-research/blob/867182859fae6b16e95717025328486459ea8ab4/research/ex1000/runs/2026-12-24-0350.md)。P0残276、全体826。268 blob、圧縮・復帰回帰、lossesとsetsのハッシュ・Lean・有理計算・Z3再生に成功。複数口座の順序制約・決定損失の前提は専門側を参照。外部実装は対象外。

### 04:34 JST 中間受領
[157件の台帳](https://github.com/veygrit-sys/Ethereum-research/blob/d84a61711a4dafd2473a47e782cf47708a09ea4a/research/ex1000/runs/2026-12-24-0350.md)。P0残240、全体790。308 blob、圧縮・復帰回帰、反復と隣接の追加2パッケージで固定Lean、厳密算術、SAT/SMTを再生。独立補完と相関可の条件を分離。実装、数学的新規性は未確定。

## 反復照会のプライバシー　2026-12-24 04:50枠の途中経過
[EX18〜EX20・研究履歴](https://github.com/veygrit-sys/Ethereum-research/blob/b4984884dc48f0322e19db8c152005ed5b3734ce/research/ex1000/runs/2026-12-24-0450.md) · [集約台帳](https://github.com/veygrit-sys/Ethereum-research/blob/b4984884dc48f0322e19db8c152005ed5b3734ce/research/ex1000/aggregation/status.json) · [統合回帰](verification_latest.json)

新規60受入（証明30、限定17、反証13）。P0残141、全体残691。固定456ピン、圧縮14・復帰6、追加3パッケージのSHA256・公理・独立計算を照合。固定版の対数モジュールを欠くEX08-014は部分を維持。外部実装への適用と査読は未確認。歴史的記録の数値とは別時点の集計。

## 反復照会のプライバシー　2026-12-24 05:50 JST枠の最終監査

EX08-014の固定ベルヌーイ3点について、対数余りからFisher二次近似の誤差区間・順序を形式証明。標準公理のみの新規Lean9宣言と、別表現による有理区間3件・負例6件。固定Mathlibの不足モジュールは隔離構築し、メタimport一行を明示した。対数本体へのSAT/SMTは対象外。共通ゲートは別に再生した。[専門側の証明と再現](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/977527f077b553b631012343d5dbae00fb807383/reports/06-20261223/ex1000/residual-kl-20261224-0550)。

全P0原IDの受入450、残0（証明175・有限189・反証86）。全EX1000残550はP1。終端重複0、中核／代表の残キュー0。最終回帰で固定692 blob、圧縮14件、復帰6件、EX1000再集計と既存ソルバー条件を確認。今回の証明パッケージは固定取得版とmainを照合して再生。外部査読、実装一般、数学的新規性は保留。[共通台帳](https://github.com/veygrit-sys/Ethereum-research/blob/123dcfcdc93e46ea3ae1987387920d897df3e3ae/research/ex1000/progress.tsv)・[最終監査](https://github.com/veygrit-sys/Ethereum-research/blob/123dcfcdc93e46ea3ae1987387920d897df3e3ae/research/ex1000/runs/final-audit-20261224-0550.json)・[先行研究](https://github.com/veygrit-sys/Ethereum-research/blob/123dcfcdc93e46ea3ae1987387920d897df3e3ae/research/ex1000/prior450/mapping.tsv)・[統合回帰](verification_latest.json)。


## 2026-12-24 11:50 JST枠・距離選択の一般化（追加受領15）

[共通固定定理](https://github.com/veygrit-sys/Ethereum-research/tree/e0474273f6f9d14e900c3302c7e65b393a6a9780/research/ex1000/unification/15)・[検証受領](replay-updates/20261224-unification-15/receipt.json)。等間隔有限支持・共通整数質量・固定平均費用の3局所損失条件からTV最小解への含意を一般化。TV、Hellinger、三角識別度に適用。Lean12宣言と独立厳密有理数28,034行対、局所4,160件。SAT/SMTは14の既存条件を超えて実行していない。本枠累計の新規監査はLean130・SAT682・SMT690。一般化/対応未完387、P0/P1残0、原判定変更なし。本文の日英v1.1は既存の実測結論を変更しないため保持、数理補足は次回改訂候補。新規性未確認。

### 2026-12-24　有限長の因果方策と公開フロー

第6報 EX17-017で、私的な種・履歴を持つ因果方策から補対率モデルの最適上界までを接続。追加Lean 50宣言、有限SMT 2件を受領。既存の412件および実運用の範囲を更新するものではない。[統合記録](replay-updates/20261224-unification-57/README.md)。

### 2026-12-24　通信長選択で等事前を外した場合

EX08-022の三つの通信長を維持し、平均費用の重みを変えたときの最適解の境界を追加。分母4以上の反例族をLeanと有限検算で照合した。[統合記録](replay-updates/20261224-unification-58/README.md)。

### 2026-12-24　復帰の三工程に対する期限成功率の境界

EX22-015で周辺分布の誤差と工程間の依存を同時に許す場合を検証。TV予算1/6の期限成功率は[0,3/4]。独立モデルとの条件を区別する。[統合記録](replay-updates/20261224-unification-59/README.md)。

### 2026-12-24　二進有理数の厳密受理のビット費用

EX35-020で、既約の二進有理数の受理に必要な期待・最悪のビット数と、一括閾値比較との決定の一致を受領。[統合記録](replay-updates/20261224-unification-60/README.md)。

### 2026-12-24　可測な私的乱数を含む有限長の上界

EX17-017の補対率モデルで、可測な私的方策を有限の決定表へ写し、出力分布と期待省略数を最適フローまで形式的に接続。有限支持の種を置く必要がなくなった。[統合記録](replay-updates/20261224-unification-61/README.md)。

### 2026-12-24　補完率の選択と観測長・距離

EX17-020で、固定補完格子のTV最小点が観測長で変わる例と、Hellinger・両方向KLの積分布での順位を受領。[統合記録](replay-updates/20261224-unification-62/README.md)。

### 2026-12-24　回数集約の条件と統一研究56〜63の照合

枠ごとの確率が異なる独立二値列で、尤度比を回数に集約できる必要十分条件を追加。統一研究56〜63の固定版・最新main・200モデルと412件の対応を照合。[統合記録](replay-updates/20261224-unification-63/README.md)。

### 2026-12-24　回数と完全観測の相互再現

公開出力の回数から、共通の確率核で両候補の順序付き分布を復元できる条件を追加した。第56〜64回の照合は [統合記録](replay-updates/20261224-unification-64/README.md) から追跡できる。

### 2026-12-25　圧縮形式とgzip水準を分離した合成追試

同一の合成経路で圧縮水準を揃え、共有がない場合に辞書JSONが容量を増やす例を受領。統合リプレイの3入力は同一blob。[受領記録](replay-updates/20261225-ten-codec/README.md)
