"""Render the synthetic evidence as an offline, static review page."""
from html import escape
import json
from pathlib import Path


def table(evidence):
    lines = []
    for row in evidence:
        value = row["mockValue"]
        if isinstance(value, dict):
            value = value.get("observedBalance", value.get("number"))
        values = [row["network"], row["flow"], value, len(row["mockTrace"]),
                  row["requestBytes"] + row["responseBytes"]]
        lines.append("<tr>" + "".join(f"<td>{escape(str(x))}</td>" for x in values) + "</tr>")
    return "\n".join(lines)


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("result.json").read_text())
    totals = data["totals"]
    negative = sum(totals.values()) - totals["success"]
    print(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>BNB Light Wallet — offline evidence</title>
<style>
body {{margin:0; font:16px/1.6 system-ui,sans-serif; color:#17232d; background:#f5f6f2}}
main {{max-width:880px; margin:auto; padding:clamp(18px,5vw,64px)}}
h1 {{font-size:clamp(30px,5vw,49px); line-height:1.07; letter-spacing:-.035em; margin:0}}
.notice {{border-left:4px solid #937217; padding:.6em 1em; font-weight:600; background:#fff5d4}}
.wrap {{overflow-x:auto; border:1px solid #d1d8d6; border-radius:10px; background:white}}
table {{border-collapse:collapse;width:100%;text-align:left}}
th,td {{padding:.58em .9em; border-bottom:1px solid #e6ebe7; white-space:nowrap}}
th {{background:#e6ede8}}
td:nth-child(n+3) {{font-variant-numeric:tabular-nums}}
</style>
</head>
<body><main>
<h1>BNB Light Wallet</h1>
<p class="notice">Synthetic, read-only replay. No live RPC, Nym route or balance verification.</p>
<p>{totals["success"]} successful fixture runs and {negative} expected rejections across four SDK configurations. The SDK reported the observed balance as unverified.</p>
<div class="wrap">
<table>
<thead><tr><th>SDK configuration</th><th>Flow</th><th>Mock value</th><th>Requests</th><th>JSON bytes</th></tr></thead>
<tbody>{table(data["evidence"])}</tbody>
</table>
</div>
<p>Mock payload sizes include each request and response. Transport overhead and live latency require separate evidence.</p>
</main></body></html>""")
