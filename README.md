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
| `data/transactions/*.xlsx` (18 files) | 50,200 | one row per transaction, 10:00–20:00, 7 days/week |
| `data/Product.xlsx` | 80 | 9 categories, 33 product types, prices $19–$999 |
| `data/Store.xlsx` | 3 | |
| `data/Product_img.xlsx` | 80 | generated image URLs and prompts (see Approach) |

Totals: **$8,777,145 revenue · 50,200 transactions · 53,707 units · AOV $174.84**. The source has no cost, promotion-flag, customer-ID or visitor-count fields.

## Skills

- **Data preparation:** a Power Query folder connector over 18 monthly files, with a mixed-type time column repaired on load
- **Data modelling:** a star schema with one fact table, three dimensions and a 1:1 image table, in a 2.5 MB file
- **DAX:** about 50 measures, including category-specific segmentation thresholds, compounded growth and guarded year-over-year comparisons
- **Analytical reasoning:** dividing the revenue gap into volume and order value, with category mix and hourly profiles as cross-checks
- **Dashboard design and storytelling:** three report pages, synced slicers, a custom theme and an image tooltip page
- **Python automation:** a resumable script that generates an 80-image product set

## Tech Stack

![Power BI](https://img.shields.io/badge/Power%20BI-F2C811)
![Power Query](https://img.shields.io/badge/Power%20Query%20M-742774)
![DAX](https://img.shields.io/badge/DAX-0F6CBD)
![Excel](https://img.shields.io/badge/Excel-217346)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)

## Results

- **The revenue gap comes from transaction volume, not merchandising.** Long Island City takes 39.8% of revenue, Paramus 32.1% and Red Hook 28.0%. Average order value is $175.07, $174.36 and $175.08, category mix differs by 1.4 percentage points or less, and the hourly profiles are nearly identical. Volume explains 98% of the gap to Paramus and all of the gap to Red Hook. They are three sizes of the same shop. The data has no visitor counts, so it shows that the gap is the number of transactions, not why one branch attracts more of them.
- **Weekends carry the business.** Saturday and Sunday make 46.3% of revenue: $26,066 per weekend day against $12,079 per weekday (2.16×). 17:00 is the peak hour in every store overall, and in 17 of the 21 store and weekday combinations.
- **Revenue is concentrated in a fifth of the range.** 19 of 80 products make half of revenue, the top 10 make 31.9% and the bottom 20 make 8.3%. Sofas & Armchairs alone bring in $2.38M (27.1%).
- **Growth is modest but real.** H1 2026 closed at $2,939,238 against $2,746,491 in H1 2025 (+7.0%). More transactions (+7.7%) drove it, while average order value slipped 0.6%. Monthly revenue ranges from $390,918 (Feb 2025) to $575,150 (Nov 2025).
- **Orders are small.** 1.07 units per transaction, and 7.0% of transactions hold two units of the same product. Revenue moves with the number of transactions, not order size.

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
    A["<b>1. Frame</b><br/>turn 'which branch is best?'<br/>into a testable question"] --> B["<b>2. Test</b><br/>volume or order value?<br/>mix? hours?"]
    B --> C["<b>3. Pivot</b><br/>branches behave alike,<br/>so look at products and time"]
    C --> D["<b>4. Choose</b><br/>model and measures,<br/>with their trade-offs"]
    D --> E["<b>5. Limit</b><br/>leave out what the<br/>data cannot support"]
```

### 1. Frame the problem

"Which branch performs best?" has an easy answer: Long Island City. That answer does not say what to do. I split the question into two explanations that lead to different actions:

- **Customers buy different things or spend more:** the fix is merchandising.
- **The branch handles more transactions:** the fix is whatever drives volume, and merchandising will not help.

### 2. Test both explanations

Revenue is transactions × average order value, so the gap can be divided between the two.

| Gap against Long Island City | Revenue gap | From transaction volume | From order value |
|---|---|---|---|
| Paramus | $678,212 | 98.1% | 1.9% |
| Red Hook | $1,036,273 | 100.0% | 0.0% |

Two further checks could have overturned this result, and both supported it. Category mix differs by at most 1.4 percentage points between branches, and the share of transactions in any hour differs by at most 0.8 points.

### 3. Pivot

The branches turned out to be one shop at three sizes, so comparing them further would add little. The useful differences are **which products** earn the money and **when** the stores trade. The report therefore gives a full page to products, and the branch page pairs its scorecards with demand timing.

The report also moved away from its [design plan](docs/dashboard-design-plan.md):

- **Promotion analysis dropped.** Ten products have a second price exactly 15% lower, on 562 lines (3.8% of revenue). With no promotion flag, a promotion cannot be told from a price change, and with no cost field, nothing shows whether it paid.
- **Drill-through pages replaced by a tooltip.** The product photo and monthly trend appear on hover, so the reader stays on the page.

### 4. Choose a solution, and what each choice costs

| Decision | Alternative | Why this one | Trade-off |
|---|---|---|---|
| Star schema | One flat table | Product, store and date filter every measure the same way, and YoY needs a proper date table | More relationships to maintain |
| Folder connector over 18 files | Append 18 queries by hand | A new month is a refresh, not a rebuild | Every future file must keep the same columns |
| Force `transaction_time` to text, then parse | Auto-detect the type | The column is *time* in 2025 and *text* in 2026, and auto-detect gives about 16,800 errors | One extra step to maintain |
| Store `Sales` as a column | Compute it with `SUMX` | Simpler measures | Slightly larger model |
| Images in their own table, 1:1 with products | Merge into `DIM_product` | Keeps prompts and URLs out of the product dimension | An extra table, and a filter that runs both ways |
| Median **within each category** | One median for all products | Prices run from $19 to $999, and price and revenue rank almost identically (Spearman 0.90), so one median mostly sorts by price | High and low are relative to a category, so products are not comparable across categories |
| **Compounded** monthly growth | Average of the growth rates | +20% then −20% is −4%, but the average says 0% | Harder to explain to a non-technical reader |
| YoY returns "n/a" for 2025 | Leave it blank or 0% | The data covers 18 months, and 0% would read as flat performance | Cards look empty in 2025 |

The category median changes the high or low revenue label of **20 of 80 products**. With one global median, no Lighting product could rank as high, and the median price was $314 in the high group against $69 in the low group. With category medians the gap narrows to $239 against $89.

### 5. Data model

```mermaid
erDiagram
    DIM_product ||--o{ FACT_Transaction : "product_id"
    DIM_store ||--o{ FACT_Transaction : "location_id = store_id"
    DIM_date ||--o{ FACT_Transaction : "Date"
    DIM_product ||--|| DIM_img : "product_id (filters both ways)"

    FACT_Transaction {
        int transaction_id
        date Date FK
        time Time
        int store_id FK
        int product_id FK
        decimal Unit_Price
        int Transaction_Qty
        decimal Sales
    }
    DIM_product {
        int product_id PK
        text Product
        text Product_Category
        text Product_Subcategory
    }
    DIM_store {
        int location_id PK
        text Store
    }
    DIM_date {
        date Date PK
        int Year
        text Quarter
        text Month_Year
        text Week_Day
    }
    DIM_img {
        int product_id PK
        text image_filename
        text image_prompt
        text final_url
    }
```

The grain is one row per transaction: 50,200 rows and 50,200 unique transaction ids. The store key has two names, so the relationship joins `store_id` to `location_id`. Measures sit in `_Measures`, and the report uses 46 of them. Two helper tables are not drawn.

### Product images

The dataset had product names but no pictures. [`scripts/generate_product_images.py`](scripts/generate_product_images.py) generates one image per product with FLUX via the Pollinations API. A shared style block keeps the 80 images consistent, and seeding each request with the product id makes the set repeatable. **The images are AI-generated, not real product photography.**

## What the data cannot tell you

- **No visitor counts:** the report shows that one branch has more transactions, not why.
- **No cost field:** no margin or profitability view.
- **No promotion flag:** price drops are visible, but whether they were promotions is not.
- **No customer ID:** no repeat-purchase or customer segmentation analysis.
- **One product per transaction:** what customers buy together cannot be studied.

I left these gaps visible rather than estimate them. The figures in Approach can be recomputed with `python scripts/check_readme_figures.py`.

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
├── scripts/                             # FLUX image generator, README figure check, palette.txt
├── assets/                              # GIF, page PNGs, report PDF, generated product images, icons
└── docs/                                # design plan, Maven entry, technique inventory
```
