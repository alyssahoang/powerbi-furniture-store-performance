# Furniture Store Performance – Which branch performs best, and why?

> **Answer:** Long Island City leads with 39.8% of revenue because it rings up more transactions, not because customers spend more or buy different things. Average order value is about $175 in all three branches. Weekends carry 46% of revenue, and half of all revenue comes from 19 of 80 products.

![Furniture Sales Performance dashboard walkthrough](assets/furniture-store.gif)

**[View the live report](https://app.fabric.microsoft.com/view?r=eyJrIjoiM2Y0MjBiOWQtNWZjNS00MGQwLTg5YzEtNzY5ZjRlNDBkMjM0IiwidCI6IjYwNGJiNDE0LTgyYmItNDk5ZS1iMWRkLWNmYTNiYWZkM2E1YyIsImMiOjEwfQ%3D%3D)** · [Report export (PDF)](assets/report-export.pdf) · [Design plan](docs/dashboard-design-plan.md)

## Goal

Build an end-to-end Power BI report for a three-branch furniture retailer that answers five questions:

- Which branch performs best, and is the gap explained by what customers buy or by how many transactions each branch handles?
- On which days and at which hours do the stores actually trade?
- Which products and categories generate revenue, and how concentrated is it?
- Which products are gaining ground and which are losing it year over year?
- Is the business growing, and does it show seasonality?

## Context

The retailer has branches in Long Island City, Paramus and Red Hook. It supplied eighteen monthly transaction files (January 2025 – June 2026), a product list and a store list. The retailer is fictitious.

| Source | Rows | Notes |
|---|---|---|
| `data/transactions/*.xlsx` (18 files) | 50,200 | one row per transaction line, 10:00–20:00, 7 days/week |
| `data/Product.xlsx` | 80 | 9 categories, 33 product types, prices $19–$999 |
| `data/Store.xlsx` | 3 | |
| `data/Product_img.xlsx` | 80 | generated image URLs and prompts (see Approach) |

Totals: **$8,777,145 revenue · 50,200 transactions · 53,707 units · AOV $174.84**. The source has no cost, discount, customer-ID or visitor-count fields.

## Skills

- **Data preparation:** a Power Query folder connector over 18 monthly files, with type and key repairs on load
- **Data modelling:** a star schema with one fact table and four dimensions, a marked date table, and a 2.5 MB model
- **DAX:** about 50 measures, including category-specific segmentation thresholds, compounded growth and guarded year-over-year comparisons
- **Analytical reasoning:** separating a volume effect from a mix effect using average order value, category mix and hourly profiles
- **Dashboard design and storytelling:** three report pages, synced slicers, a custom theme and an image tooltip page
- **Python automation:** a resumable script that generates an 80-image product set

## Tech Stack

![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black)
![Power Query](https://img.shields.io/badge/Power%20Query%20(M)-742774)
![DAX](https://img.shields.io/badge/DAX-0F6CBD)
![Excel](https://img.shields.io/badge/Excel-217346?logo=microsoftexcel&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)

## Results

- **The revenue gap comes from transaction volume, not merchandising.** Long Island City takes 39.8% of revenue, Paramus 32.1% and Red Hook 28.0%. Average order value is $175.07, $174.36 and $175.08, category mix differs by 1.3 percentage points or less, and the hourly profiles are nearly identical. They are three sizes of the same shop. The data has no visitor counts, so it shows that the gap is the number of transactions, not why one branch attracts more of them.
- **Weekends carry the business.** Saturday and Sunday make 46.3% of revenue: $26,066 per weekend day against $12,079 per weekday (2.16×). The peak hour is 17:00 in every store, every day.
- **Revenue is concentrated in a fifth of the range.** 19 of 80 products make half of revenue, the top 10 make 31.9% and the bottom 20 make 8.3%. Sofas & Armchairs alone bring in $2.38M (27.1%).
- **Growth is modest but real.** H1 2026 closed at $2,939,238 against $2,746,491 in H1 2025 (+7.0%). Monthly revenue ranges from $390,918 (Feb 2025) to $575,150 (Nov 2025).
- **Baskets are tiny.** 1.07 units per transaction and 7.0% multi-item, so revenue moves with the number of transactions, not basket size.

### Report pages

| Executive Overview + Store & Demand | Product Intelligence (with image tooltip) |
|---|---|
| ![](assets/page-overview-and-store-demand.png) | ![](assets/page-product-intelligence.png) |

1. **Executive Overview:** KPI cards with prior-year deltas and sparklines, monthly revenue vs LY, trend and forecast, store and category splits.
2. **Product Intelligence:** segmentation quadrant, Pareto chart with 80% line, top 10 with rank movement, top gainers and decliners YoY, and a report-page tooltip showing the product photo beside its monthly trend.
3. **Store & Demand:** per-store scorecards and forecast, revenue by calendar day, day × hour heat map, and top trending products with images.

Slicers are synced across pages. A custom theme (warm Japandi palette, one type family, matched SVG icon set) means new visuals inherit the formatting.

## Recommendation

These follow from the descriptive data above. They are not tested interventions.

- **Treat the branch gap as a transaction-volume question.** Mix and order value are the same everywhere, so merchandising changes will not close it. Look at what drives transaction counts at Paramus and Red Hook: location, opening hours, local marketing.
- **Staff and stock for the weekend and the 17:00 peak.** A weekend day earns 2.16× a weekday.
- **Protect the 19 products that make half the revenue.** Watch their availability, and review the bottom 20, which make 8.3% together.
- **Close the data gaps before the next review:** add cost, promotion flags, customer IDs and visitor counts, so margin, discount impact, repeat purchase and conversion can be measured.

---

## Approach

```mermaid
flowchart LR
    A["<b>Source</b><br/>18 monthly Excel files<br/>+ product, store, image workbooks"] --> B["<b>Power Query</b><br/>fix types and keys, load"]
    B --> C["<b>Star schema</b><br/>FACT_Transaction<br/>+ 4 dimensions"]
    C --> D["<b>DAX</b><br/>~50 measures"]
    D --> E["<b>Report</b><br/>3 pages, synced slicers"]
```

**Power Query**
- Folder connector over the 18 monthly files so a new month is a refresh, not a rebuild.
- `transaction_time` is a *time* value in the 2025 files and *text* in the 2026 files, and auto-detect produces about 16,800 errors. It is forced to text, then parsed explicitly.
- Store key mismatch (`store_id` vs `location_id`) fixed on load; `Sales` materialised as a column.

**Model:** star schema with `FACT_Transaction` (50,200 rows) and `DIM_product`, `DIM_store`, `DIM_date`, `DIM_img`, `_Measures`. Auto date/time is off, there is one marked date table, and the model stays at 2.5 MB. `Furniture-Sales-Performance.vpax` is the model export.

**DAX (about 50 measures):** four worth calling out:
- Segmentation thresholds use the **median within each category**, not a global average. Across a $19–$999 range a single threshold just sorts by price.
- **Rank movement** compares current and prior-period rank, surfacing products slipping while still in the top half.
- MoM growth is **compounded**, not averaged (+20% then −20% is −4%, not 0%).
- YoY measures are **guarded**: the calendar is 18 months, so 2025 returns "n/a" instead of a blank card or a misleading 0%.

**Product images:** the dataset had names but no pictures. [`scripts/generate_product_images.py`](scripts/generate_product_images.py) generates one image per product with FLUX via the Pollinations API. Every prompt gets the same style block (white background, high-key studio light, three-quarter angle, no props), and each request is seeded with the product id so the 80-image set regenerates identically. The script is idempotent and resumable, re-encodes through Pillow, and writes the public URLs back into `Product_img.xlsx`, where the column is typed as *Image URL* for Power BI. **The images are AI-generated, not real product photography.**

## What the data cannot tell you

- **No visitor counts:** the report cannot say why one branch has more transactions, only that it does.
- **No cost field:** no margin or profitability view.
- **No list-price reference or promotion flag:** discounting cannot be measured.
- **No customer ID:** no repeat-purchase or customer segmentation analysis.

These gaps were left visible rather than estimated.

## Run it

1. Open `Furniture-Sales-Performance.pbix` in Power BI Desktop (June 2025 or later).
2. If prompted, repoint the folder source to `data/transactions/` and the three workbooks in `data/`.
3. To regenerate images: `pip install requests pillow openpyxl`, then `python scripts/generate_product_images.py --help`.

## Structure

```text
powerbi-furniture-store-performance/
├── Furniture-Sales-Performance.pbix
├── Furniture-Sales-Performance.vpax     # model export (tables, measures)
├── data/                                # 18 monthly files + product / store / image workbooks
├── scripts/generate_product_images.py   # FLUX image generator + palette.txt
├── assets/                              # GIF, page PNGs, report PDF, generated product images, icons
└── docs/                                # design plan, Maven entry, technique inventory
```
