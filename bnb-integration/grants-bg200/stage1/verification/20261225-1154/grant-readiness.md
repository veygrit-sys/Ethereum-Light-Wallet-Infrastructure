# BNB Chain Grants 応募判定

2026-12-25 JST。6ゲートの旧状態は前回検収から継承。根拠を更新した行は03と04。ゲート変更なし、PASS 1/6、SUBMISSION_READY 保留。

| GRANT | 旧 → 今回 | 今回の判断 |
|---|---|---|
| 01 募集・個別資格 | PARTIAL → PARTIAL | 公式ページの申請導線を確認。Husky合同会社の個別適格性と現行フォーム項目の最終照合が必要。 |
| 02 目的適合 | PASS → PASS | 公共向け BSC・opBNB 開発者ツールとしての提案。2025 H2 Wishlist は版を固定したテーマ資料。現行募集の必須条件の証拠とは区別する。 |
| 03 技術証拠 | PARTIAL → PARTIAL | 実形式を模したレシート63件、新版100万件×3、同一条件1,000件比較を追加。状態証明・確定性・復帰の統合検収、p95、第三者追試は保留。 |
| 04 提出物 | PARTIAL → PARTIAL | 英語提案書に添付できる非公開の再現証拠を追加。公開可能な技術リンク、依存ライセンス、第三者再現、費用案の一本化は保留。 |
| 05 積算・重複助成 | PARTIAL → PARTIAL | 過去に規模の異なる見積案がある。対象成果物・人時・単価・期間を一本化し、費目ごとに既存助成との重複を資料で確認するまで申請額を未確定とする。 |
| 06 申請決裁 | BLOCKED → BLOCKED | 法人情報・連絡先・資金調達等の最新情報と、公開・最終提出の明示承認が必要。 |

[募集・申請導線](https://www.bnbchain.org/en/grants) ／ [Wishlist 2025 H2の固定版](https://github.com/bnb-chain/community-contributions/blob/cea6403bbea815af002370d5a78b567de87938d6/2025/2025h2.md)

## 提案書への技術証拠差し替え案

The prototype is a non-custodial BSC and opBNB payment-review SDK. The offline adapter checks synthetic JSON-RPC receipts and separates candidate invoice matches from cases that require review. Conflicting or missing observations remain on hold. The Stage1 matcher also returned the expected states and invoice IDs in three isolated one-million-row synthetic runs. Candidate matches carried zero incorrect invoice IDs in these fixtures. The next grant milestone is independent replay with documented proof, finality and recovery conditions and comparable performance measurements. These fixtures establish regression behavior under the stated assumptions. Live provider compatibility and external reproducibility still need evidence.

この原稿は既存の `../../Proposal.md` の技術証跡の更新案。公開、提出、配信、実通信、送金は保留。
