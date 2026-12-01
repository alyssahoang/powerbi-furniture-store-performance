"""Recompute the README's analytical claims from the raw Excel files.

Run from the repo root:  python scripts/check_readme_figures.py   (needs pandas, openpyxl)
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"

files = sorted((DATA / "transactions").glob("*.xlsx"))
tx = pd.concat([pd.read_excel(f) for f in files], ignore_index=True)
tx["sales"] = tx.unit_price * tx.transaction_qty
tx["date"] = pd.to_datetime(tx.transaction_date)
tx["hour"] = pd.to_datetime(tx.transaction_time.astype(str), format="mixed").dt.hour
tx = tx.merge(pd.read_excel(DATA / "Product.xlsx")[["product_id", "product_category"]], on="product_id")
tx = tx.merge(pd.read_excel(DATA / "Store.xlsx"), left_on="store_id", right_on="location_id")
print(f"{len(files)} files, {len(tx):,} rows, {tx.transaction_id.nunique():,} transaction ids, ${tx.sales.sum():,.0f}")

print("\nBranch gap: volume effect vs order-value effect (midpoint decomposition)")
g = tx.groupby("store").agg(revenue=("sales", "sum"), n=("sales", "size"), aov=("sales", "mean"))
top = g.loc["Long Island City"]
for name in ("Paramus", "Red Hook"):
    b = g.loc[name]
    gap = top.revenue - b.revenue
    volume = (top.n - b.n) * (top.aov + b.aov) / 2
    print(f"  Long Island City vs {name}: gap ${gap:,.0f}, volume {volume / gap:.1%}, order value {1 - volume / gap:.1%}")

mix = tx.pivot_table(index="product_category", columns="store", values="sales", aggfunc="sum")
mix = mix / mix.sum()
hours = pd.crosstab(tx.hour, tx.store, normalize="columns")
peaks = pd.crosstab(tx.hour, [tx.store, tx.date.dt.dayofweek]).idxmax()
print(f"  largest category-mix difference {(mix.max(axis=1) - mix.min(axis=1)).max():.2%}")
print(f"  largest hourly-share difference {(hours.max(axis=1) - hours.min(axis=1)).max():.2%}")
print(f"  17:00 is the peak in {(peaks == 17).sum()} of {len(peaks)} store-weekdays; store peaks {hours.idxmax().to_dict()}")

print("\nSegmentation: one global median vs a median per category (revenue)")
p = tx.groupby(["product_id", "product_category"]).agg(revenue=("sales", "sum"), price=("unit_price", "max")).reset_index()
glob = p.revenue >= p.revenue.median()
cat = p.revenue >= p.groupby("product_category").revenue.transform("median")
print(f"  price/revenue Spearman correlation {p.price.corr(p.revenue, method='spearman'):.2f}")
print(f"  products whose label changes {(glob != cat).sum()} of {len(p)}")
for label, m in (("global", glob), ("per category", cat)):
    print(f"  {label}: median price of high ${p[m].price.median():.0f}, low ${p[~m].price.median():.0f}")
no_high = glob.groupby(p.product_category).sum()
print(f"  categories with no high product under the global median: {list(no_high[no_high == 0].index)}")

print("\nPrice drops (below each product's highest observed price)")
full = tx.groupby("product_id").unit_price.transform("max")
drop = tx[tx.unit_price < full]
ratio = (drop.unit_price / full[drop.index]).round(3)
print(f"  {len(drop)} lines, {drop.product_id.nunique()} products, price ratio {ratio.min():.2f} to {ratio.max():.2f}, {drop.sales.sum() / tx.sales.sum():.1%} of revenue")

print("\nGrowth, H1 2026 vs H1 2025")
h = tx[tx.date.dt.month <= 6].groupby(tx.date.dt.year).agg(revenue=("sales", "sum"), n=("sales", "size"), aov=("sales", "mean"))
print("  " + ", ".join(f"{c} {v:+.1%}" for c, v in h.pct_change().iloc[-1].items()))
