# 任意整数期限の達成範囲を状態フローで計算

2026-12-24 JST。EX22-015の直列復帰モデルについて、任意の非負整数所要時間と整数期限で、履歴列挙LPと累積時間の状態フローLPの達成範囲が一致することをLeanで確認した。各工程の周辺分布への誤差予算を保ち、共通刻みで期限を縮尺できる。[専門原本](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/tree/9326299a94da016a26a06ecfa1408888964281e8/research/ex1000/unification-68)・[共通台帳](https://github.com/veygrit-sys/Ethereum-research/tree/78e72eed04ac0d031d30bb7a63b019145490adcc/research/ex1000/unification/68-receipt)。

19宣言、SAT 12 SAT・12 UNSAT、SMT 40 SAT・40 UNSAT、厳密な履歴再構成90件、縮尺65,520列。状態フローと経路LPの10工程比較は420変数と59,049変数で、同じ区間0〜13/40。合成計時はそれぞれ7.44 msと1.409 sの中央値。再取得した16 blobをオフライン再生し、統合回帰の別照会28有限・3 SMTも成功。

第65〜68回の追加は、異なる周辺を持つ3工程、任意工程数の上下端と区間全体、任意整数期限へと続く。Lean追加は計82宣言。元の1,000問の判定と200モデル、限定412件の対応を再照合し、対応漏れ0、新規EX加算0。保存版の3入力は同一blob、LW-007未完、LW-009限定。本番適用・実測比較と学術的新規性は保留。統合論文2.0の実測・結論は維持。[受領表](receipt.json)・[再生ログ](check.log)。
