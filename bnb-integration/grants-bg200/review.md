# BG200 — 登録前レビュー
[公式Grants](https://www.bnbchain.org/en/grants) → [一覧](https://github.com/bnb-chain/community-contributions) → [2025 H2](https://github.com/bnb-chain/community-contributions/blob/main/2025/2025h2.md)。2026年専用募集要件とはみなさない。Dev=Web3 Developer Tooling 公共財、Pay=同決済ツールとNew Frontiersの決済、Privacy=Privacy Protectionの周辺（秘匿取引自体は対象外）、AI=AI-native paymentsの補助。中心160問、周辺40問。研究台帳は申請の納品約束と区別。
 
## 既存資産と優先順位
- P30・X15・Q15を先に。BFR-GRANT-04。 [Request Network](https://github.com/RequestNetwork/requestNetwork) のinvoice形式とpayment-detection、[viem](https://viem.sh/docs/actions/public/waitForTransactionReceipt) のレシート待機・置換通知は既存。単純な検出を独創性に含めない。差分仮説は相反する請求帰属、取消、再実行の共通テストと証拠レベルの明示。P06–10は入力IDを信頼しない別試験が必要。Xは[BSC](https://github.com/bnb-chain/bsc)と[opBNB](https://github.com/bnb-chain/opbnb)の状態語彙を独立に検証する。
- R20・F20。BFR-GRANT-03。[Dataflow](https://research.google/pubs/the-dataflow-model-a-practical-approach-to-balancing-correctness-latency-and-cost-in-massive-scale-unbounded-out-of-order-data-processing/)の遅着と順序、[Lamport](https://lamport.azurewebsites.net/pubs/time-clocks.pdf)の半順序が先例。時刻順だけで因果性や確定を仮定しない。F02とF19は同一請求を共有する場合を除外し、F14は有限先行列と公平性を明記。[Mathlib](https://github.com/leanprover-community/mathlib4)で既知補題を先に検索。Lean未実行。
- V25・C20。BFR-GRANT-01/02。[EIP-1186](https://eips.ethereum.org/EIPS/eip-1186)、[EIP-1898](https://eips.ethereum.org/EIPS/eip-1898)、[viem](https://viem.sh/docs/actions/public/getProof)、[EthereumJS](https://github.com/ethereumjs/ethereumjs-monorepo)を基準とする。取得と検証を分ける。共有辞書そのものは既知。欠損時の再送込みで効果が残るかを差分に限定する。
- B15。BFR-GRANT-05/06。Node標準APIで構築と照合を分離。B01は初期構築、B04は未登録検索。B01/02/06は今回の限定測定。製品間比較は未実施。
- D25・A15は後回し。[Nym](https://github.com/nymtech/nym)と既存PW-A02を先に使う。D16–20は経路切断時の回帰試験だけ。V10は網分離、D22は加盟店分離。D08はURL、D20は経路再開。D01–05は同一の学習・評価分割で事前頻度ベースラインと比較。Aは[Safe](https://github.com/safe-global/safe-smart-account)の既存権限モデルと突合、送信なし。
 
## 検査の限界
sources.txt は入力名、元リポジトリ・参照・パス、取得SHA、ローカルGit blob SHA、行数。台帳間の再録を含む延べ8765件。4,800問、EX1000、モデル200、VC720、XCH700、BFR36、KB1309。VCHは原文を使い対応表は再加算しない。再実行は入力を指定名に置きcatalog.tsvとscan.pyのみkb/に置く。空のout/を作り python audit.py 次に python kb/scan.py out/questions.tsv >out/kb.tsv 。実行前に全SHA照合。
短文の文字2連続集合Diceで最近傍を付け、内部完全一致、件数、入力・評価欄を検査。KBは別途公式scan.pyの重み付き照合。短いモデル名も上位に来るためスコアを同値性と解釈しない。P07とX12は請求ID上書きと網別資産換算に分離、Q07は順序復元に限定。既知機能の応用115、既存PW再利用5、差分精査80。全件候補。一次資料の分野別スクリーニングのみ。各問の原論文との双方向証明・OSS全版との機能比較・査読は未完。新規性認定0。登録後も同値なら親IDへの試験として管理、独立解決数に加算しない。
