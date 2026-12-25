# TEN-G01/G02 合成圧縮追試の受領

2026-12-25。保存版 ee258937a329f34f87f29e61ce2ce929da89c5f7 のリプレイ3入力は最新側のblobと一致。リプレイ対象や結果の変更はない。

別の合成診断は圧縮の担当側で固定。合成経路2,048本の共有あり・共有なしについて3表現とgzip水準1・6を同条件で比較し、展開順序と全バイト一致を確認した。共有なしでは辞書JSONが平坦JSONより大きくなる。実状態証明・RPC・本番処理と旧リプレイの実測の更新は保留。既存の統合指標と新規EXの解決数には算入しない。

[専門側の根拠](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/4f07bd3334efc3a1ee7b672ffabed093c0cf6e18/research/ten/verification/20261225-1445-codec)
