# EX22-013・EX22-015　既存の一様周辺の閉形式を独立照合

2026-12-24 JST。EX22-013で、期限4を固定した平均判定と全実現保証の最小不一致は2工程と[既存04](https://github.com/veygrit-sys/Ethereum-research/blob/f744edd7e3c99f4e0a67036fae5ee7defef3b42d/research/ex1000/unification/04/capacity/README.md)に記録済み。新規の反例として加算しない。今回追加したのは、同じく04にある1〜3の固定一様周辺での閉形式を、EX22-015の[固定状態フロー](https://github.com/veygrit-sys/Ethereum-Wallet-Recovery/blob/9326299a94da016a26a06ecfa1408888964281e8/research/ex1000/unification-68/check.py)と照合した独立検算。

- 1〜14工程、全ての整数期限0〜3n+1の343条件で、状態フローLPの両端が04の式と一致。1〜5工程の55条件は直接の全履歴LPでも一致。
- 13設定で下端と上端の等号は26 SAT、区間外は26 UNSAT。Z3のunknownは0。工程数14までのLP比較は数値提案を有理数に復元して閉形式と照合した。一般の同値性は第68回のLean定理、閉形式本体の証明は04の記録に拠る。
- 当初の397 proved、412 bounded、191 refutedと個別対応件数を維持。指定された重点17件は16条件付き一般化、1計時条件と別命題。200モデルの5役割を最新原票と照合した。モデル間の相互含意、全原問の形式化、新規性と外部査読、実装での評価は継続課題。次は、同じ復帰工程を並列化または打切り付きにする場合に必要な状態情報の照合を進める。

[再現](uniform-crosscheck.py)・[結果](uniform-crosscheck.json)。指定依存のblobはスクリプトで照合する。固定比較版と紙面の主要結論・実測値への変更は不要。
