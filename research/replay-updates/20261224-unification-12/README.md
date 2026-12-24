# 統一研究12の差分受領（2026-12-24 JST 11:50枠）

[一般停止保証・Lean](https://github.com/veygrit-sys/Ethereum-research/tree/6cac06664a26aee99282cc2fae1c1d0987f42646/research/ex1000/unification/12) ・ [専門原本](https://github.com/veygrit-sys/Ethereum-Query-Privacy/tree/c295af1ebeba37c88014c64f11d4d5699c51548a/reports/06-20261223/ex1000/unification-12) ・ [固定6ファイルと実行条件](receipt.json)

EX08-025の独立再現と実装境界：平方根和の符号・同率判定を既知の分離限界で有限終了させる。Lean12宣言は積境界・区間・符号・零判定、符号多項式の整数性は手証明。SAT16（床値限定）・SMT24（QF_NRA固定根号）、180554比較の独立照合、原N8の4660逆転を再現。40bitだけでは判定できない同費用の巨大整数合成例を3件確認。適応方式は同入力で計時・割当量とも悪化、正しさの保証を改善。旧判定不変、一般化・対応未完388→387、全体P0/P1残0。保存版3入力と本番実装は不変、差分検査のみで新規標本なし。11の共通環境ゲート再利用。前回受領・論文初版・LW-007未完/LW-009限定を保持。
