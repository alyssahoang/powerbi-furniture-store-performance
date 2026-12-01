"""Draw the README chart (light and dark SVG) from the raw Excel files.

    python scripts/make_charts.py        (needs pandas and openpyxl)
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
THEMES = {
    "light": dict(bg="#ffffff", ink="#191919", soft="#666666", line="#b8bec6", a="#257de0"),
    "dark": dict(bg="#0d1117", ink="#efefef", soft="#9c9c9c", line="#565d66", a="#338ced"),
}
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

tx = pd.concat([pd.read_excel(f) for f in sorted((ROOT / "data" / "transactions").glob("*.xlsx"))])
tx["sales"] = tx.unit_price * tx.transaction_qty
tx = tx.merge(pd.read_excel(ROOT / "data" / "Store.xlsx"), left_on="store_id", right_on="location_id")
g = tx.groupby("store").agg(orders=("sales", "size"), value=("sales", "mean")).sort_values("orders", ascending=False)
print(g.round(2).to_string())


def draw(t):
    W, H, top, row, bar = 960, 290, 128, 44, 22
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}" role="img">',
         '<title>Branches differ in the number of orders, not in what each order is worth</title>', f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
         f'<text x="24" y="38" font-size="22" font-weight="600" fill="{t["ink"]}">Branches differ in the number of orders, not in what each order is worth</text>',
         f'<text x="24" y="62" font-size="15" fill="{t["soft"]}">Revenue = number of orders × average order value. January 2025 to June 2026</text>']
    for left, width, key, title, top_value, fmt in ((180, 290, "orders", "Number of orders", 20000, "{:,.0f}"), (600, 250, "value", "Average order value", 180, "${:,.2f}")):
        o.append(f'<text x="{left}" y="104" font-size="15" font-weight="600" fill="{t["ink"]}">{title}</text>')
        o.append(f'<line x1="{left}" y1="{top - 8}" x2="{left}" y2="{top + 3 * row}" stroke="{t["line"]}"/>')
        for i, (name, r) in enumerate(g.iterrows()):
            y, e = top + i * row + (row - bar) / 2, left + r[key] / top_value * width
            if key == "orders":
                o.append(f'<text x="{left - 14}" y="{y + 16}" font-size="15" text-anchor="end" fill="{t["ink"]}">{name}</text>')
            o.append(f'<path d="M{left},{y} H{e - 4:.1f} Q{e:.1f},{y} {e:.1f},{y + 4} V{y + bar - 4} Q{e:.1f},{y + bar} {e - 4:.1f},{y + bar} H{left} Z" fill="{t["a"]}"/>')
            o.append(f'<text x="{e + 10:.1f}" y="{y + 16}" font-size="15" fill="{t["ink"]}">{fmt.format(r[key])}</text>')
    return "\n".join(o + ["</svg>"]) + "\n"


for name, theme in THEMES.items():
    (ROOT / "assets" / f"orders-vs-value-{name}.svg").write_text(draw(theme), encoding="utf8", newline="\n")
