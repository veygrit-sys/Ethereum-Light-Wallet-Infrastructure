# 合成トライの転送量と順列番号の統合受領

2026-12-24 JST。EX09の8件とEX10の10件を追加対応（条件付き5、既知の系13）。原票維持。累計139/412、未対応273。次はEX11-001。

[共通の証明と対応表](https://github.com/veygrit-sys/Ethereum-research/tree/401fc3e007c47d3ec7fe7c3e7d5ede899f1f10ed/research/ex1000/unification/21)・[圧縮側の検算・実測](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/fb8fad5acc824d325adb247d00254c6797ab6f5b/research/ex1000/unification-21)。[固定受領表](receipt.json)・[検査結果](check.log)。Lean12宣言の公理監査。合成内容クラスの独立SAT4・SMT4（各2 SAT、2 UNSAT）。31/32/33 Bの内包境界と、方向別に別送する場合の費用を区別。索引順位計算は同じ16,384個の入力系列で約5.3倍。元の6要素ではリスト方式が速かった。

[比較保存版](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/tree/ee258937a329f34f87f29e61ce2ce929da89c5f7) の3入力を保持。圧縮側の新規ファイルは合成費用式・検算用で、保存済み比較の実装・入力ファイルに変更なし。復帰側の固定受領版も変更なし。新しい現場指標や実装の置換はなく、統合RPC論文3.2の改訂条件には該当しない。LW-007は未完、LW-009は限定。

`python3 -B check.py COMMON COMPRESSION ORIGINALS PREV_COMMON PROGRESS`。ORIGINALSの配置は受領表のlocal列。内容クラス計数は既知のRLPと無符号同一原本モデルに限る。
