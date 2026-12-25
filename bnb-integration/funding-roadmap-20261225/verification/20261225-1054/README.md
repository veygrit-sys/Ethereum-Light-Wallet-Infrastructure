# 2026-12-25　資金審査向けのオフライン証拠

固定の [BFR台帳](../../work.tsv) と [応募ゲート基準](../../readiness-gates-20261225.md) への追補。BFR-NYM-02・05・06、FUND-01・02、GRANT-04・05に対応。元の36工程と数学研究の解決数は維持する。

`node run.mjs /path/to/bnb-integration/sdk.ts` でSDKのGit blobを検査後、模擬トランスポートを注入する。比較側はコード内の固定fixtureと期待するJSON-RPCの順序。BSC/opBNBの本番・テスト用設定名4種×高さ・ヘッダ・残高の3操作で12成功。全送信位置での模擬停止36、chain ID不一致12、応答ID不一致12、値の形式不一致12、途中のヘッダ変更4は意図した通り拒否。停止試験では後続の模擬呼び出しを確認しなかった。残高の出力は観測値のみで `status=unverified` を維持する。

- [固定結果](result.json) と [ローカル表示](preview.html)。`python3 -B preview.py` で表示を再生成。リモート呼出しは持たない。
- [ローカル計時](timing.json)。`--timing` は各構成・各操作30反復。p50/p95は同一端末ローカル実行の比較情報。Nymと直通の比較、ネットワーク待ち時間、実メモリや機器性能を表さない。
- [HACKの四資料の下書き](hack-drafts.md) と [GRANT英語提案・三段階積算](grant-draft.md)。
- [30ゲート](gates.tsv) と [五制度の根拠・次の工程](programs.md)。`python3 -B status.py ../../readiness-gates-20261225.md` で30行を再生成。

今回の状態変更は HACK-05、GRANT-04の NOT_VERIFIED から PARTIAL の2箇所。HACKの実経路・実用証拠と公開4リンクは保留。共通封印検証は環境記述の欠落により未通過。新たな数学定理や採択額、実測ネットワークを主張しない。
