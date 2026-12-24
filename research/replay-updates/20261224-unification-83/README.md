# 指定期限だけを観測する標本生成　統合受領

指定深さmまでに終了したかだけを観測する場合、上限となる期限葉の両出力数を2ᵐ⁻ⁿで除した切り捨てが、任意のn≤mで同時達成できる。受理率1/3・m=2では1ビットで半分が終了、2ビットで3/4が終了。実際の停止深さを公開すると1ビット終了は不可能。Lean 13宣言、155条件、SAT 2/2、SMT 4/4。複数期限、一般の期限後継続、実時計測は対象外。 [専門証拠](https://github.com/veygrit-sys/Ethereum-State-Proof-Compression/tree/0598a7863627184391664ab53e2244c91cd9895f/research/ex1000/unification-83) [共通受領](https://github.com/veygrit-sys/Ethereum-research/tree/2123fd794e8f9ab66d52c6a39b010a524744a1ec/research/ex1000/unification/83-receipt)

統合回帰はSAT検査28とSMT照合3。保存3入力のblobを照合。LW-007未完、LW-009は限定試験。 [保存基準](https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/ee258937a329f34f87f29e61ce2ce929da89c5f7/docs/replay-20261224.md)
