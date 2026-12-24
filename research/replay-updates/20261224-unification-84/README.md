# 複数期限の観測と期限後の最小ビット費用　統合受領

固定した複数の観測期限について、次の観測期限から逆算する上界を各深さで同時達成する。期限後も含む正確な生成・停止確率・最小期待ビット費をLean 35宣言で監査。受理率1/3・期限3の期待費用は17/8で、各未確定枝で同じ閾値法を続ける9/4より小さい。補助検算は656組、SAT 3/3、SMT 6/12。実通信と本番性能は未評価。 [専門証拠](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/a1a165a66ae99746b8e3c172d009c7b19d8c9f32/research/ex1000/unification-84) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/b145ee7be31447439e236d18ff63676f9bfe9623/research/ex1000/unification/84-receipt)

統合回帰はSAT検査28とSMT照合3。保存3入力のblobを照合。LW-007未完、LW-009は限定試験。 [保存基準](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee258937a329f34f87f29e61ce2ce929da89c5f7/docs/replay-20261224.md)
