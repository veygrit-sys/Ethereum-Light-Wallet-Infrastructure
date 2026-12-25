# BNB Chain Grants 20万ドル拡張候補（2026-12-25 JST）
ユーザー提案4テーマの記録・評価。現行の15万ドル統合検証基盤を主申請候補として維持。200kは代替拡張案であり加算予算ではない。研究候補の登録のみ、提出・公開・課金・実資金・実ネットワークなし。ハッカソン/MVB等への並行応募は以前の方針どおり対象外。

## 根拠・修正
- [公式助成金案内](https://www.bnbchain.org/en/grants)：通常最大USD200,000、評価後の条件合意を要する。採択確率や満額保証はない。[Wishlist 2025 H2](https://github.com/bnb-chain/community-contributions/blob/main/2025/2025h2.md)と[2026ロードマップ](https://www.bnbchain.org/en/blog/tech-roadmap-2026)、[2026 H2ロードマップ](https://www.bnbchain.org/en/blog/bnb-chain-h2-2026-tech-roadmap-doubling-down-on-speed)を区別。
- [Erigon自身の2023-04-27報告](https://erigon.tech/blog/erigon-receives-200000-grant-from-bnb-chain-to-advance-technological-roadmap/)でUSD200,000、チーム増員・診断・回帰試験等への支援を確認。[2025-11-25 BNB公式](https://www.bnbchain.org/en/blog/important-update-bnb-chain-client-support-and-erigon-sunset)は2025年末のErigonサポート終了とReth-BSC追加を発表。過去の採択額は比較資料であり現在の採択基準の証明ではない。2023年以降採択がないとの断定は根拠不足。
- 公共財、段階検収、保守可能性、比較可能な証拠を重視。各成果物の公開・第三者監査・テスト網/本番網展開は別途許可と実現可能性確認が必要。採択や第三者統合を実績として記載しない。

## EX200-A AIエージェント決済・経済基盤 | 最優先拡張候補
元案：BNB/BEP-20でLLM/API/データ/他エージェントに支払うウォレット、上限・許可リスト・人間承認、マイクロペイメント・エスクロー。3/6/9/12ヶ月でSDK、チャネル、3統合、監査・OSS公開。
現状：[BNB Agent SDK](https://www.bnbchain.org/en/blog/bnbagent-sdk-is-now-live-on-bnb-chain-mainnet-the-modular-standard-for-identity-commerce-payment-and-memory-in-ai-agents)と[Agent Studio](https://www.bnbchain.org/en/bnb-agent-studio)はすでにウォレット、身元、支払い、タスクなどを提供。x402/MPP、ERC-8004/8183、B402との互換性を優先。全決済レイヤーの再開発や唯一性を主張しない。
差分候補：独立した支出制限の検証・取消と期限の監査・再試行/重複支払い防止・受領と照合の証拠規格・決済結果への確定性ラベル。既存BG200 A/P/R/Q/F と BG24 A、既存4案件A/C、150k統合SDKを再利用。読み取り専用監査API/SDK/CLIと合成ケースから着手。許可バイパス、実資金や送金鍵なし。合成1万件で承認済み上限、請求帰属、取消・再送、独立正解表、保留率、漏洩を比較。将来のチャネル/エスクローは不足機能の証拠と専門監査が条件。
拡張予算仮説：追加500h×100 USD=50k、現行1500hと重複せず合計2000h/12ヶ月（約38.5h/週）。1人かつ他研究併行のため工数実現可能性・単価・監査費を再積算、期間変更も選択肢。未承認。寛容な全件保留で安全達成としない。

## EX200-B プライバシー保護型DeAI推論 | 次点・独立候補
元案：TEEとZKで機密入力を守り推論結果をオンチェーン検証。4/8/12ヶ月のTEEプロトタイプ、証明統合、2実証。
現状：[公式Privacy Whitepaper案内](https://www.bnbchain.org/en/blog/introducing-bnb-chains-privacy-whitepaper-public-settlement-private-books)はBrevis・Primus・zkPass等既存検証技術を紹介。比較先としてTEE SDKとZK推論ライブラリの対象版、ハードウェア/モデル対応、証明コストを確認する。代替が少ないとの断定は禁止。
差分候補：モデルID・前処理版・入力コミットメント・出力の紐付け、attestation失効と再生、検証済み範囲の明示。TEEの信頼前提とZKの証明対象は別。固定単一モデルと合成データのみ、正解一致・証明生成/検証時間・メタデータ漏洩・失効時保留。BG24 B05/B06、既存4案件Bの07、BG200 D/Fを親とする。ハードウェア未取得なら仮定付き模型に留める。別の新規申請・予算は未決定。

## EX200-C RWAコンプライアンス/流動性 | 補完候補
元案：譲渡制限・適格性・規制報告と価格透明性を統合。4/8/12ヶ月が例。
現状：[公式RWA基盤](https://www.bnbchain.org/en/solutions/tokenization/rwa-real-world-assets)にはKYC/AML等の機能が掲載。[CAS20](https://www.bnbchain.org/en/blog/introducing-cas20-a-token-standard-for-stablecoins-and-rwas)（2026-12-09）はコンプライアンスリスト・権限・メモ・日次再評価を備える標準。新規トークンや重複コントラクト開発を優先しない。
差分候補：CAS20等の読取専用検査API、版・有効期限・取消・基準価格の証拠、データ欠測、監査用選択開示。VeyChainの責任境界、BG24 C03–06/D04、既存4案件C/D。合成台帳の正解一致、失効した資格で適格判定0、未取得や古い価格の明示。法域別の法律・業務審査は専門家確認が必要。法令適合を保証しない。発行体パイロット・実取引・外部監査は未確認。

## EX200-D 検証可能AIオラクル・証拠監査 | 長期候補
元案：AIによる公開情報の収集・根拠提案、人間審査、異議対応と監査の仕組み。4/8/12ヶ月、既存システムとの連携例。
現状：[公式2025-10-17 Prediction Market Oracle RFP](https://www.bnbchain.org/en/blog/rfp-for-prediction-market-oracle)は出所・異議処理・客観データと主観判断の区別を求め、既存UMA・MOOV2・RedStoneを例示。募集状況は未確認。
差分候補：中立的な公開事実の根拠・時刻・転載の独立性・後日訂正の再生可能な証拠API。AI提案と事実確認・人間の最終判断を分離。BG24 D04/D05、既存4案件Dの16、A05/A06の遅着監査。模擬公開事実の解釈差・訂正・根拠不足を比較して保留率/誤断定数を報告。市場の運営、賭け、資金決済は対象外。

## 既存台帳への紐付け
150kの300件（acceptance300.tsv）とBG24、Ethereum-research research/cross4800/BNB_GRANT_PORTFOLIO_JA.mdの既存18テーマ・4案件を親とする。A〜Dの4つは企画候補、独立数学問題数や解決数に加算しない。候補の比較・工数積算・一次資料追跡を毎時研究の余力で行い、まずAの既存SDKとの差と適用条件を確認。新しい検収項目は既存同値性・回帰試験・追加価値を確認してから登録する。15万ドル本計画の優先度を維持し、合意・需要根拠・実装・工数が揃った場合のみ20万ドル申請案を再評価。
