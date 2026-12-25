# 五制度応募ゲート (2026-12-25 JST)
## 判断規則
募集と準備を分ける。公式募集案内は受付フォームの動作や個別資格の保証ではない。OPEN/REGISTERABLE、FORM_PRESENT、SPECIFIC_EVENT_UNCONFIRMED、INTAKE_UNCONFIRMEDを区分。
各制度6ゲートを PASS（指定された証拠あり、テーマ適合だけのPASSは実装完了を意味しない）/PARTIAL/BLOCKED/NOT_VERIFIED で記録。全6 PASS、最新募集・期限・個別資格再確認、個別提出許可のときだけ SUBMISSION_READY。全PASSでも採択確率や資金額を保証しない。公式条件と社内推奨条件を分離: INTERNALは公式必須条件ではない。実装試験の合格は対象・分母・ログ・バージョン・独立参照・失敗を示す。技術目標は30反復や3ヒアリング等の社内基準であり、公式要件や既達成としない。資金目的なので完成した研究件数を応募条件にしない。
HACK: 登録可・作品未準備。GRANT: 公式フォーム案内あり、提案は今すぐ準備可、5制度の中で研究助成の最短候補。MVB: 随時募集・事業MVP等未確認。BIA: プロジェクト申請窓口あり・対象イベント未確認。PQ: 公式制度公表・一般研究受付/個別資格未確認。現在5/5が全ゲート通過したわけではない、0/5 SUBMISSION_READY（提出承認と資料完成未確認）。現時点でエントリー登録と最終提出を混同しない。
## 30ゲート
|制度|番号|種別|状態|基準|現時点の証拠・不足|BFR元工程|
|---|---|---|---|---|---|---|
|HACK|01|OFFICIAL|PARTIAL|公式の参加資格・既存コード使用・期限・Nym枠条件の確定|開催中、参加登録案内あり。既存コード資格の個別確認が未完|FUND-01|
|HACK|02|OFFICIAL|PASS|Nym枠のテーマ適合：BNBウォレットのネットワーク秘匿|現行SDK/Nym研究はテーマ適合。これは実経路確認ではない|NYM-01|
|HACK|03|OFFICIAL|BLOCKED|全送信経路を分類し、Nym/直通例外と送信元IP比較、迂回検知又は防止を証拠化|合成試験のみ。実通信の別許可とNym稼働環境が必要|NYM-01,02,04|
|HACK|04|OFFICIAL|BLOCKED|BNB上で3フローの実動作と遅延測定根拠を作成。内部目標は各同条件30反復、失敗とp50/p95を記録|既存SDK合成37試験、復帰12条件、実経路/実測未実施|NYM-04,05,06|
|HACK|05|OFFICIAL|NOT_VERIFIED|有効なコード・アプリサイト・X紹介・動画の4リンク、審査配点4項目の根拠|4つの提出用リンクの完成・公開は未確認|FUND-01|
|HACK|06|INTERNAL|BLOCKED|公開前レビュー、機密・個人情報検査、ライセンス、提出承認|外部公開/提出は未承認、申請時の追加規約も要確認|FUND-05,06|
|GRANT|01|OFFICIAL|PARTIAL|研究者/法人の応募資格、公式申請フォームの受付、適用条件確認|研究者向け公式応募案内あり。個別資格・フォーム完了未確認|FUND-02,06|
|GRANT|02|OFFICIAL|PASS|BNB public-good developer toolingの提案と想定利用者、エコシステム貢献を説明|BSC/opBNB軽量SDK、復帰、通信圧縮という提案はテーマ適合|GRANT-01,04,06|
|GRANT|03|INTERNAL|PARTIAL|対象版アダプタの最小動作、正常/負例/欠測を独立参照と比較。測定はbytes/CPU/RAM/失敗|既存合成SDKと研究成果あり。応募用の統合・同条件再現表は未確認|GRANT-01,02,03,04,05|
|GRANT|04|INTERNAL|NOT_VERIFIED|英語提案書、参照可能な証拠、先行比較、限界、OSSライセンス保守計画|ロードマップと研究台帳あり。完成した英語応募資料は未確認|GRANT-05,06,FUND-02,05|
|GRANT|05|INTERNAL|PARTIAL|3段階の検収条件・期限・積算額・人件費・他助成との費目分離|概略計画あり。確定積算と予算分離の検証なし|FUND-02,04|
|GRANT|06|INTERNAL|BLOCKED|正確な申請者情報、現行フォーム全項目の確認と提出承認|外部提出・資料公開承認なし|FUND-06,BIZ-06|
|PQ|01|OFFICIAL|BLOCKED|Binance公式の一般研究応募窓口・募集時期・申請主体の個別資格の確認|制度発表のみ。Post-Listing channelが当社向け一般受付とは確認できない|FUND-03|
|PQ|02|OFFICIAL|PASS|耐量子移行・OSS研究・ウォレット互換性の制度テーマ適合|BPQ-01..12のテーマと簡易費用比較あり|PQC-01,02|
|PQ|03|INTERNAL|PARTIAL|ML-DSA-65/SLH-DSAの公式仕様・版ピン留め、基準実装と同条件比較|公式参照と12個の算術検算のみ、署名/実装性能実測なし|PQC-01,02,05|
|PQ|04|INTERNAL|NOT_VERIFIED|鍵移行・復旧の安全モデル、異常系テスト、必要な形式証明、未証明の明示|計画あり。検算は移行安全性の証明ではない|PQC-03,04,06|
|PQ|05|INTERNAL|NOT_VERIFIED|英語提案・技術導入ガイド・OSS公開計画・3段階予算と検収|成果物未確認|FUND-03,04,05|
|PQ|06|INTERNAL|BLOCKED|権利・情報公開範囲・申請主体・外部提出の承認|外部提出未承認|FUND-06|
|MVB|01|OFFICIAL|PARTIAL|随時募集に対する法人/創業者の参加資格・申請内容・参加条件確認|公式随時応募案内あり。個別条件未確認|BIZ-06,FUND-06|
|MVB|02|INTERNAL|PARTIAL|BNBを使う事業仮説と対象顧客、顧客課題を具体化|軽量ウォレット/VeyID案あり。顧客妥当性は未検証|BIZ-01,PROD-01,02|
|MVB|03|INTERNAL|PARTIAL|動くMVPで主要3フローを独立参照と比較し、失敗時の挙動とデモを説明|合成SDK基盤あり。投資用MVP完成は未確認|PROD-01,03,05,06|
|MVB|04|INTERNAL|NOT_VERIFIED|最低3件の顧客ヒアリング又は同等の検証根拠（事前承認）、競合比較|顧客検証成果・比較資料未確認|BIZ-01,03|
|MVB|05|INTERNAL|NOT_VERIFIED|英語ピッチ、単位経済性・収益モデル・12か月計画・資金使途、一人開発体制|申請用資料未確認|BIZ-02,06,FUND-04|
|MVB|06|INTERNAL|BLOCKED|投資条件/公開範囲/参加負担を確認し提出承認|外部提出・投資条件への同意なし|FUND-06|
|BIA|01|OFFICIAL|BLOCKED|対象イベント、応募受付、会場/オンライン、参加資格、BNB配備の助成要件の確定|公式プロジェクト応募案内あり。適格イベント未特定|BIZ-04|
|BIA|02|INTERNAL|PARTIAL|BNB活用の初期事業として顧客課題とエコシステム貢献を提示|事業構想あり。適用価値は未検証|BIZ-01,05|
|BIA|03|INTERNAL|PARTIAL|動くMVPと再現可能な3分デモ|合成SDKあり。イベント向けMVP未確認|PROD-01,02,04,BIZ-05|
|BIA|04|INTERNAL|NOT_VERIFIED|対象イベントに応じたBNB配備計画・実証範囲・提携計画|配備と提携実績は未確認|BIZ-04,05|
|BIA|05|INTERNAL|NOT_VERIFIED|英語ピッチ・資金使途・事業ロードマップ、MVBとの重複費目を分離|申請用完成資料未確認|BIZ-02,05,FUND-04|
|BIA|06|INTERNAL|BLOCKED|イベント参加負担・公開条件・外部提出承認|外部提出未承認|FUND-06|
## 評価根拠
- bnb-integration/funding-roadmap-20261225/README.md・work.tsv、bnb-integration/binance-funding-research-20261225.md、bnb-integration/privacy1500/nym220/README.md（最新取得blob: 418713dcfbcfbb48a55f980f463e97fd87e3bf5f）。Nym追加検証ファイルの存在は確認したが、全個別結果の再実行は今回行っていない。既存の正式解答台帳を上書きしない。
- https://www.hackquest.io/hackathons/BNB-Privacy-Hackathon （Nymの審査・提出要件、終了2027-01-16 08:59 JST）
- https://www.bnbchain.org/en/grants
- https://www.bnbchain.org/en/programs/mvb
- https://www.bnbchain.org/en/programs/bnb-incubation-alliance
- https://www.binance.com/en/support/announcement/detail/b22b2ee7892c40daa7033f7c9298955a
## 毎時評価
最新ソース・BFRと同時に状態を見直し、変化だけ日付・証拠コミット・不足・次作業と共に保存。HACKの締切と不足、GRANTの短期準備、PQ窓口、MVB/BIAへ還元できるMVPを優先。PARTIALやNOT_VERIFIEDをPASSにしない。実通信・外部公開・応募・投資交渉・実資金・課金は明示許可なく行わない。条件を満たすとき応募候補と次の承認事項を報告する。保留や制度条件が変わったときは再判定。
