# Privacy / VeyChain / Hackathon / 追加研究 4,800件

[既知の数理の正本](https://github.com/veygrit-sys/Mathematical-Knowledge-Base/tree/a667c91d4f4edbddaa1f14c6fee9314ac0f38942/integrated) ・ [元ID別の導出・参照先](knowledge-1309.tsv) ・ [適用条件と訂正](https://github.com/veygrit-sys/Mathematical-Knowledge-Base/tree/a667c91d4f4edbddaa1f14c6fee9314ac0f38942/integrated/review.tsv)。IDをキーに参照し、分類と検証範囲を区別する。
各リポジトリの index.tsv を ID で和集合にする。P 1500 は従来の privacy1500/questions.tsv、V 1500 は Veygrit-Research の vey-1.md 〜 vey-5.md と veychain.tsv、H 800 と X 1000 は各 cross4800/questions.tsv に本体がある。ideas.md は H 原案。最初は P の Nym 220 件。試験は合成データ限定。課題登録は解決を意味しない。

|veygrit-sys 配下|ブランチ|ディレクトリ|担当ID|うち新規|
|--|--|--|--:|--:|
|Ethereum-research|research/privacy1500|research/cross4800|1370|620|
|Veygrit-Research|research/privacy1500|research/cross4800|2815|775|
|Ethereum-Light-Wallet-Infrastructure|research/bnb-privacy-light-wallet|bnb-integration/cross4800|615|405|

X は PL 200、AR FB AI 各150、AC PQ 各100、TM BR FM 各50。100事例に基礎5・応用5。H は NI ZA ZE AN FL FO PP HI 各100。条件と比較対象を含めて読む。反例と実装評価の要求を分け、個別の再送や価格差の課題は成功条件を具体化した。

## 読み方
Ethereum-research の models.md に12モデル、適用条件と反例、Common.lean に証明部分を収録。lemma は利用候補。統合側 NYM.md に欠測の影響。nearest は全文類似、cross は他研究群の近傍。表記の正規化後、条件込み一致なし。phrasing.tsv は設問文の反復50群。review.tsv は類似度0.72以上2534組の作業区分による機械判定で、意味の一致を排除しない。isomorphism.tsv は75モデルのみ。原問を削除しない。

sources は同じテーマの文献・仕様・実装の参照先。S は sources.tsv、L は従来の refs.tsv。known-tool は既知の手法を含むもの、application は応用候補、unresolved は未判定。いずれも問題全体の新規性を認定しない。個別の判定には文献の該当節、仮定と結論の対応、差分、独立再現を残す。

## 再現
上表順に checkout 済みディレクトリ cross4800 の絶対パスを E,V,W に設定。空の作業領域、Python と numpy、scikit-learn、Lean 4.30.0 を使用。
```bash
mkdir -p src stage/{0,1,2}
cp "$E"/{cases,candidate,hack,sources.tsv,ideas.md} src/
cp "$E"/../privacy1500/{models.tsv,refs.tsv} src/
cat "$V"/vey-{1..5}.md >src/vey.md
i=0
for d in "$E" "$V" "$W"; do cp "$d"/../privacy1500/questions.tsv src/p$i.tsv; i=$((i+1)); done
tail -n+2 "$E/inputs.tsv" | awk '{print $2"  src/"$1}' | sha256sum -c -
python "$E/build.py"
(cd stage/0 && python "$E/check.py")
lean "$E/Common.lean"
python "$W/coverage_extra.py"
```
