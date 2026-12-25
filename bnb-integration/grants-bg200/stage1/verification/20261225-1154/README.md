# BG200 第1段階のレシート検収
2026-12-25 JST。BNB Chain Grants の内部資料。基準は BNB 専用枝の `14b82fb4083a23f74574d698f625dff971dbc75f`。対象は BFR-GRANT-04 と BFR-GRANT-05 の部分証拠。

| 元ID | 合成入力と期待値 | 結果 | 残る条件 |
|---|---|---|---|
| BG-X01、X02、X04 | 56/204 の指定、同じ tx/log を別網で分離、対象外網は拒否 | 7件一致 | RPC の実装差、X03・X05〜10、および実網の由来 |
| BG-Q01〜05 | 欠測、同じ上流の重複、同じ上流の矛盾、高さ・ブロック・送信元・金額の相違は保留 | 18件一致。整合時は観測一致 | 上流群の実際の独立性、時間窓、実ネットワーク試験 |
| BG-V04 | 宣言済みの3群が全一致しても確定0 | 2件一致 | 認証済みブロックヘッダ、収録証明、確定性の判定 |
| 形式・境界 | ステータス、ログとの対応、ログ添字、数量の型、取消、ERC-721型、ゼロ、uint256上限 | 36件一致 | 特殊トークン、実装固有フィールド、永続化 |
| BG-B01〜06 | 新版で100万件の固定合成入力を単独プロセス3回。別に記述した状態・請求IDの期待値と各行を比較 | 各回100万行一致、誤帰属0、保留45% | 独立第三者の追試、p95、メモリ上限の目標、実際の保留率 |

アダプタはレシート成功、取引・ブロック・添字の一致を検査し、ERC-20 Transfer の送信元・宛先・整数数量を保持する。送信元は観測内容の一致確認に使い、申告者・注文の認証には使わない。比較する内容は正規化した正額 Transfer とレシートの位置・状態。手数料・対象外イベントは比較範囲外。上流群の区分は試験入力の仮定。欠測は pending、値や位置の不一致は hold、全群一致は rpc_observed。収録・確定の真偽は認証済み根に対する別の検証を要する。支払候補の観測は出荷指示を発行しない。

100万件では合成した100万請求と100万正規化済み観測を使用。保留は removed、conflict、multiple、ambiguous、pending の45万件。exact candidate 25万件、誤帰属0件。残り30万件の内訳は不足5万、超過5万、該当なし15万、重複5万。分母は照合出力100万件。故意に配合した入力なので実運用の保留率を示さない。結果の順序付きSHA-256は3回一致。照合時間は10.756〜12.426秒、中央値11.257秒。プロセス全体のピークRSSは2,179,348〜2,201,660 KiB。1,000件の同一入力を用いた線形参照と索引方式の比較では両方式の出力が一致。中央値118.795→18.770 ms、ピークRSS中央値50,120→43,716 KiB。線形参照と独立期待値は別の検査。100万件では前者を実行していない。計測はNode 24.24.0、Linux x64。デコード・実RPC・証明の時間は含めず、旧版の100万件計測と別に記録した。

## 再実行

リポジトリの Stage1 を作業ディレクトリとし、同じ版の Node.js を使用する。トップレベルの旧SDK回帰はBG200ディレクトリで `node test.mjs`。Stage1では次を実行する。

```sh
node check.mjs
node ui.mjs
cd verification/20261225-1154
node check.mjs ../../reconcile.mjs
node --max-old-space-size=6144 million.mjs ../../reconcile.mjs 1000000 index
node million.mjs ../../reconcile.mjs 1000 index
node million.mjs ../../reconcile.mjs 1000 linear
```

旧SDK 30、Stage1 256、HTML埋め込みコードの模擬DOM 39、追加レシート63の各アサーションが通過。模擬DOMは実ブラウザの表示検収を含まない。固定ゲートは environment.json 不在で初期化停止。SAT・SMT・Lean・公理監査は未実行。再開には封印済み環境のマニフェストとハッシュ照合が必要。

## 既存方式と出典

- EIP-1474 の Quantity/Data と eth_getTransactionReceipt、EIP-658 の status、ERC-20 の Transfer を形式根拠に使用。試験用の網IDは56/204。本番SDKとの相互運用は未確認。[EIP-1474](https://eips.ethereum.org/EIPS/eip-1474) [EIP-658](https://eips.ethereum.org/EIPS/eip-658) [ERC-20](https://eips.ethereum.org/EIPS/eip-20)
- viem の対象関数は取得と整形。今回の比較軸は請求の一意性と保留、取消・復帰の再現手順。APIと照合規則の双方向対応および機能同等の性能比較は未確認。[固定ソース](https://github.com/wevm/viem/blob/0abb1d104e9464523ee83f1bc5136ebdae1dc2da/src/actions/public/getTransactionReceipt.ts)
- Request Network には支払検出の実装がある。送付先や参照の割当が異なる構成との比較には、同じ業務入力と期待値が必要。今回の回帰試験だけでは新規性・同値性を認定しない。[固定ソース](https://github.com/RequestNetwork/requestNetwork/tree/ac1275e7b8616e765133307d68ae0ba27e797473/packages/payment-detection)

次は BG-X03・X05〜10 の形式差と BG-V01〜03 の認証境界。BSC 側の基準と opBNB 側の確定性条件を区別し、欠測・誤根・再編成時の合成負例を既存専門側のアダプタに結び付ける。
