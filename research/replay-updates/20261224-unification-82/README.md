# 出力と停止深さの独立を課したビット費用　統合受領

出力を読取ビット数から独立にする場合、既約分母bに対する最小未終了確率は (2ⁿ mod b)/2ⁿ。全深さで達成する親子ラベルまで確認。受理率1/3で期待値8/3ビット、停止の独立性を課さない場合の2ビットと区別する。Lean 43宣言、58,311接頭辞、SAT 5/3、SMT 9/9。実装計時は合成30,000入力に限定。 [専門証拠](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/82d51a392789e94533eb22e21f955434d704147a/research/ex1000/unification-82) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/a55075fcf095beac754f07bbbeebd61a9d67db52/research/ex1000/unification/82-receipt)

統合回帰はSAT検査28とSMT照合3。保存3入力のblobを照合。LW-007未完、LW-009は限定試験。 [保存基準](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee258937a329f34f87f29e61ce2ce929da89c5f7/docs/replay-20261224.md)
