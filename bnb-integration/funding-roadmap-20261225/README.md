# 資金獲得優先ロードマップ — 2026-12-25 (JST)

## 目的
研究件数ではなく、五制度に適合する検証可能な成果物・審査要件・申請準備度を最大化する。既存のEthereum/BSC/opBNB/Nym/PQ/VeyChain研究を使う。一人開発で同時に5製品を作らない。共通実装を再利用し、同じ工数/経費の二重助成申請を避ける。助成・賞金・出資・現物支援は別管理し保証しない。実資金、実ネットワーク、外部提出・公開・課金は別許可なしに行わない。特にHackathonの実経路証拠と公開リンクは許可なしでは完成しない。外部募集が開かれていない場合は「準備済み・受付待ち」で止める。

## 5制度・申請戦略
| ID | 目的/研究テーマ | 具体成果物 | 金銭区分・条件 | 申請目標（社内日程、募集期限と区別） |
|---|---|---|---|---|
| HACK | BNB Privacy Hackathon / Nym — wallet network privacy | 高さ・ヘッダ・残高の read-only wallet、全流量台帳、経路・IP・迂回・3フロー遅延、4提出リンク | Nym部門賞金総額 $10,000、配分未確認。全体 $65,000。 | 2027-01-10内部完成、01-13提出準備、公式 UTC 01-15 23:59/JST 01-16 08:59 |
| GRANT | BNB Chain Grants / BNB Light Wallet Infrastructure | BSC/opBNB SDK、状態証明/復帰、独立性能再現、OSS保守、検収・費目 | 公式通常上限 $200,000/件。個別額・採択未確定 | 2027-01-15提案準備、01-31提出準備。受付・公開許可確認 |
| PQ | Binance Post-Quantum Support / Quantum Migration Toolkit | BSC Phase 0互換、認証移行モデル、復旧、費用比較、ベンチ、OSS移行ガイド | 基金 $10m以上は全体額。個別額・外部申請の受付時期・資格の具体確認は未完 | 2027-02-15英語研究成果・積算準備、受付確認までHOLD |
| MVB | 商用軽量ウォレット/住所非開示決済・受渡向け基盤 | MVP、顧客検証計画、競合表、事業収支・デモ・一人開発計画 | 随時応募、YZi Labs投資機会。投資額/条件未確認 | 2027-02-28申請準備 |
| BIA | 同じMVPを初期事業として実演 | イベント要件、BNB配備計画、事業デモ、提携計画 | 入賞助成は配備条件あり。MVBへの連携と現物サービスは追加現金と数えない | 2027-03-15準備、適格イベント日程確認後 |

対象先の公式資料 (2026-12-25確認、再確認が必要):
- HackQuest https://www.hackquest.io/hackathons/BNB-Privacy-Hackathon ; Nym judging: network-flow coverage 30%, routing report 25%, end-to-end BNB functionality 25%, BNB stack use 20%; at least three flows, list clearnet exceptions, source-IP comparisons, detect/prevent bypass, latency. Four submission links: codebase, app website, X product introduction, video pitch. Onchain address privacy itself is OUT OF SCOPE of this track; VeyID demonstration is business MVP, not substitute for routing. Pre-existing work/eligibility and public/private release requirements need organizer verification.
- https://www.bnbchain.org/en/blog/introducing-the-bnb-chain-privacy-hackathon-with-65-000-in-base-prizes
- https://www.bnbchain.org/en/grants ; open-source ecosystem public goods, relevance/technical review, feasibility, milestones/amount confirmation. Wishlist https://github.com/bnb-chain/community-contributions ; root reviewed, specific current items need verification.
- https://www.binance.com/en/support/announcement/detail/b22b2ee7892c40daa7033f7c9298955a ; crypto researchers/open source, migration tooling, pilot. General program timing pending; no assumption that a private non-listed company qualifies via Post-Listing channel. BSC Hooke phase 0 https://docs.bnbchain.org/post-quantum/phase-0/overview/ (testnet, mainnet availability recheck); FIPS 204/205 and official demo comparison.
- https://www.bnbchain.org/en/programs/mvb ; rolling review; investment opportunity, not guaranteed grant.
- https://www.bnbchain.org/en/programs/bnb-incubation-alliance ; early-stage, event selection, presentation, deployment-dependent grants.

## 共通構成・研究課題
A: Nymネットワーク経路の実証、B: PQ移行・互換、C: BSC/opBNB軽量状態証明/復帰SDK、D: 共通MVP（VeyID用途限定同意・決済/受渡合成デモを含む）、E: 事業検証、F: 応募証拠・予算管理。各6工程（計36）。24技術工程のうち15は既存研究再利用、9は追加の適用・検収ゲート、12は事業/申請成果物。独立数学問題36件とは数えない。詳細 [work.tsv](work.tsv); 列 priority, type, parent, question, context, deliverable, acceptance, owner, admission, KB scan result, broader nearest source, novelty. BPQは親の binance-funding-research-20261225.md、PW/EX/VC/XCH原IDと別の実行ID。XCH-STATE-CORE-04は原ケースのcore列の親。指標の30反復や0誤受理は合成・許可済み試験の目標であって実績でない。Lean/SAT/SMTは条件と環境が揃う場合に実証、未実行明示。暗号署名を自作しない、標準ライブラリ/公式参照実装を版固定。

成果物を担当に振り分け：integration = Ethereum-Light-Wallet-Infrastructure (BNB branch); privacy = Ethereum-Query-Privacy (観測モデル); compression = Ethereum-State-Proof-Compression; recovery = Ethereum-Wallet-Recovery; veygrit = Veygrit-Research (MVP事業/資金台帳)。共通既知数学はMathematical-Knowledge-Base。専門コードと定理は正本、統合側は参照と結果。各工程の状態は HOLD / READY_FOR_OFFLINE / VERIFIED_OFFLINE / WAIT_PERMISSION / VERIFIED_AUTHORIZED / SUBMISSION_READY / APPLIED (user submits only) / outcome。合成と実測を混ぜない。

## 段階別ロードマップ（目標日、採択・実装の約束ではない）
- 12/25–12/28: P0. Nym元220問から必要なものだけ抽出、経路台帳/停止/3フローのローカル最小MVP、公式規約・4提出リンクの確認と公開・通信の承認待ちを記録。Nymが外部待ちならGrants/PQを進める。
- 12/29–01/04: P0. 合成回帰、独立参照、UI最小実演、証拠収集用ツール。許可・実Nym環境が揃えばログ・経路・3フロー比較を自分の許可済み環境で実測（別途許可がない限り実行しない）。申請原稿・動画構成、Grants概要も準備する。
- 01/05–01/13: P0. 公式審査4項目の根拠と4リンクを査読、実測欠測/許可未取得は明示、提出可否を01/10に判断。締切01/16 08:59 JST。承認なく公開/提出せず、根拠欠けた作品を完成扱いしない。
- 01/14–01/31: P1. GrantsのSDK/状態証明/復帰をベースライン比較、OSS保守・検収・費目の3段階申請書を作成。既存研究の再現優先。
- 02/01–02/15: P1. PQ互換、鍵移行・復旧、通信費/検証資源比較、英語提案。Binance公式応募条件更新を確認。
- 02/16–02/28: P2. 同一共通MVPの実用性、VeyID用途同意、費用・価格仮説、競合比較、MVB資料。外部面談/顧客事実は許可後のみ。
- 03/01–03/15: P2. BIAイベント適格・事業実演、MVBの支援/投資との重複区分、応募準備・必要申請資料。募集日が変われば再計画。

## 資金獲得KPI・毎時優先
進捗は「採択確率」ではなく審査に必要な証拠の埋まりで追う。HACK: 4審査項目・4提出物、全送信分母の分類、3フロー比較。GRANT: 3検収マイルストーン、SDK/再現/費目。PQ: 公式版・2方式・移行/復帰・比較・資格/窓口。MVB/BIA: 動くMVP、顧客検証、競合、単位経済性、デモ、イベント要件。各ゲートの状態/根拠/未完理由/次の最小工程を5制度別に報告。未確認の賞金配分・採択率・実績や資金額を創作しない。申請額は工数・単価・直接費・成果物から積算、資金源間の同一費目を重複させず、現物/投資は助成現金から除外。
毎時既存のEthereum統一研究で、重複稼働を確認し、実行可能な資金関連ゲートのうち直近締切・審査上の不足を最優先。Nym実行可能なものを先行、外部待ちならGRANT/PQ、続いてMVB/BIA。既存の研究/数学/横断XCHはこれらに還元するものを優先、その他も可能な枠で継続。研究台帳と元IDを破壊しない。既存の稼働時間上限、禁止事項、差分検証、非強制更新維持。5制度の応募可否・要件・進捗を時刻別記録、ユーザー承認が必要な事項は依頼。結果確認後に成果だけ還元する。

## 初回品質・重複検査
24ファイル、7,529抽出行（再掲あり、独立件数ではない）を取得。うちKB 1,309行。scan.pyのNFC/二連集合、重み log(1310/(1+df))+1、未知重み8、weighted Dice をJSで同式再計算（Python scan.py本体は今回未実行）。KB閾値0.35以上: 0。広範囲は非重み付き二連Dice・最近傍を記録。正規化した設問と条件の完全一致 0。各36 IDの一意性、10必須列、親存在、合否条件、担当、保留状態検査。既存15件は再利用のみ、残りは検収工程/成果物で数学的新規性は未確認。意味同値性・原著全件・全repo網羅は未完。全HOLDで登録し、実施前に現行scan.py本体、最新元台帳、双方向含意または反例、原著条件を再検査。全部が独立問題でも実装済みでもない。参照済みファイル/blobは [source-manifest.tsv](source-manifest.tsv)。過去のXCH台帳にもリンクを維持する。
