# Furniture Store Performance – Which branch performs best, and why?

> [!IMPORTANT]
> **Long Island City earns the most because it handles more orders, not because its customers spend more.**
> - **Average order value** is almost the same in all three branches: about $175.
> - **Number of orders** explains 98% to 100% of the revenue gap between branches.
>
> To close the gap, the business needs more orders in the other two branches. A different product range would not do it.

![Furniture Sales Performance dashboard walkthrough](assets/furniture-store.gif)

**[View the live report](https://app.fabric.microsoft.com/view?r=eyJrIjoiM2Y0MjBiOWQtNWZjNS00MGQwLTg5YzEtNzY5ZjRlNDBkMjM0IiwidCI6IjYwNGJiNDE0LTgyYmItNDk5ZS1iMWRkLWNmYTNiYWZkM2E1YyIsImMiOjEwfQ%3D%3D)** · [Report export (PDF)](assets/report-export.pdf) · [Design plan](docs/dashboard-design-plan.md)

## Goal

Build a Power BI report that shows a furniture retailer **which branch performs best and why**, when customers buy, and which products bring in the revenue.

## Context

- **Business:** three branches (Long Island City, Paramus and Red Hook) that sell 80 products in 9 categories, priced from $19 to $999. The retailer is fictitious.
- **Data:** 18 monthly Excel files from January 2025 to June 2026, plus product and store lists.
- **Size:** 50,200 orders, 53,707 units and **$8,777,145** of revenue. Each order contains one product.

| KPI | Definition | Total |
|---|---|---|
| **Revenue** | Unit price × quantity | $8,777,145 |
| **Orders** | Number of unique transactions | 50,200 |
| **Units sold** | Total quantity | 53,707 |
| **Average order value** | Revenue ÷ orders | $174.84 |
| **Change vs last year** | (This period − same period last year) ÷ same period last year | +7.0% revenue (first half of 2026) |

## Skills

- **Data preparation:** combining 18 files with Power Query and repairing a mixed-type column
- **Data modelling:** star schema in a 2.5 MB file
- **DAX:** about 50 measures, including year-over-year, ranking and segmentation
- **Business analysis:** finding the cause of a revenue gap and testing the alternatives
- **Dashboard design:** three report pages with synced filters and an image tooltip

## Tech Stack

![Power BI](https://img.shields.io/badge/Power%20BI-F2C811)
![Power Query](https://img.shields.io/badge/Power%20Query%20M-742774)
![DAX](https://img.shields.io/badge/DAX-0F6CBD)
![Excel](https://img.shields.io/badge/Excel-217346)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/orders-vs-value-dark.svg">
  <img alt="Two bar charts. Orders: Long Island City 19,976, Paramus 16,168, Red Hook 14,056. Average order value: $175.07, $174.36 and $175.08." src="assets/orders-vs-value-light.svg">
</picture>

- **Branches:** Long Island City earns 39.8% of revenue, Paramus 32.1% and Red Hook 28.0%. The product mix and the busy hours are almost the same in all three.
- **Timing:** a weekend day earns $26,066, against $12,079 on a weekday. Weekends bring 46% of revenue, and 17:00 is the busiest hour in every branch.
- **Products:** 19 of 80 products bring half of the revenue. The 20 weakest bring 8%.
- **Growth:** revenue grew 7.0% in the first half of 2026, because orders grew 7.7%. Average order value fell 0.6%.

| Executive Overview + Store & Demand | Product Intelligence (with image tooltip) |
|---|---|
| ![Executive overview and store pages](assets/page-overview-and-store-demand.png) | ![Product page](assets/page-product-intelligence.png) |

## Recommendation

These follow from patterns in the data. They have not been tested.

| Area | Recommended action | Business reason |
|---|---|---|
| **Paramus and Red Hook** | Find out what limits the number of orders, such as location or local marketing | Order value and product mix match Long Island City, so they are not the cause |
| **Staffing and stock** | Plan for weekends and for 17:00 | A weekend day earns more than twice a weekday |
| **Top products** | Keep the 19 best sellers in stock | They bring half of the revenue |
| **Weak products** | Review the bottom 20 | Together they bring 8% of revenue |
| **Data** | Collect cost, promotion, customer and visitor data | Profit, discounts, repeat purchases and conversion cannot be measured today |

---

## Approach

```mermaid
flowchart LR
    A["<b>18</b> monthly files<br/>+ product and store lists"] --> B["Power Query<br/>clean and combine"]
    B --> C["Star schema<br/><b>50,200</b> orders"]
    C --> D["About <b>50</b><br/>DAX measures"]
    D --> E["<b>3</b> report pages"]
    A -.->|"Python<br/>recalculation"| P["Figures in<br/>this README"]
```

### 1. Business understanding

**Goal:** give the retailer a report, easy to update every month, that explains why one branch earns more, when customers buy and which products bring the revenue.

- "Which branch is best?" has an easy answer: Long Island City. That answer does not say what to do.
- **Better question:** does it earn more because customers **spend more**, or because it gets **more orders**?
- The two causes need different actions: change the product range, or bring in more orders.

### 2. Data understanding

- Confirmed that each row is one order with one product, so products bought together cannot be studied.
- Found that order time is stored as a *time* in the 2025 files and as *text* in the 2026 files.
- Found 10 products with a second price exactly 15% lower, on 562 orders (3.8% of revenue).

### 3. Data preparation (Power Query)

- Combined the 18 files with a folder connection.
- Converted order time to text first and then to time. Automatic detection gives about 16,800 errors.

### 4. Data modelling and DAX

- Built a star schema: one table of orders, linked to products, stores and dates.
- Wrote about 50 measures for KPIs, change vs last year, rankings and product segments.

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

### 5. Analysis and validation

- **Do customers spend more in the best branch? No.** Order value explains 0% to 2% of the gap.
- **Does it get more orders? Yes.** Orders explain $665K of the $678K gap to Paramus, and all of the $1,036K gap to Red Hook.
- **Do branches sell different products? No.** The share of revenue from any category differs by at most 1.4 percentage points.
- **Are they busy at different hours? No.** The share of orders in any hour differs by at most 0.8 points.
- **Can the figures be reproduced? Yes.** A Python script recalculates them from the raw files.

### 6. Key decisions and trade-offs

| Stage | Decision | Why | Trade-off |
|---|---|---|---|
| Data understanding | **Leave discounts out of the report** | Nothing in the data says whether the lower price was a promotion, and there is no cost to judge whether it paid off. | The report cannot answer questions about discounts. |
| Data preparation | **Connect to the folder, not to each file** | A new month needs only a refresh. | Every future file must keep the same columns. |
| Data modelling and DAX | **Judge each product against its own category** | Prices run from $19 to $999, so one threshold for all products mostly separates cheap from expensive. With one threshold, no Lighting product could count as high revenue. A threshold per category changes the result for 20 of 80 products. | "high" in one category cannot be compared with "high" in another. |
| Data modelling and DAX | **Compound monthly growth instead of averaging it** | +20% and then −20% is a 4% loss, but the average says 0%. | It is harder to explain. |
| Data modelling and DAX | **Show "n/a" for growth in 2025** | There is no 2024 data, and 0% would look like no growth. | Some cards look empty. |

### 7. What changed my mind

- **From branches to products and timing.** The branches turned out to be one shop in three sizes. The useful differences are which products sell and when, so the report gives them more space.
- **From extra pages to a tooltip.** The plan had separate detail pages. A tooltip shows a product's photo and trend without leaving the page.

### 8. Limitations

> [!WARNING]
> **The report shows that one branch gets more orders, but not why.** There is no data on visitors, marketing or location.

- **No cost data:** profit cannot be measured.
- **No customer ID:** repeat purchases cannot be measured.
- **18 months is too short to confirm seasonality,** since only six months appear twice.
- **The product images are AI-generated,** not real photos. [A script](scripts/generate_product_images.py) creates them with FLUX.

## Run it

<details>
<summary>Show the steps</summary>

1. Open `Furniture-Sales-Performance.pbix` in Power BI Desktop (June 2025 or later).
2. If asked, point the folder source to `data/transactions/` and the three workbooks in `data/`.
3. To recheck the figures and redraw the chart:

```bash
pip install pandas openpyxl
python scripts/check_readme_figures.py
python scripts/make_charts.py
```

4. To regenerate the images: `pip install requests pillow openpyxl`, then `python scripts/generate_product_images.py --help`.

</details>

## Structure

<details>
<summary>Show the folders</summary>

```text
powerbi-furniture-store-performance/
├── Furniture-Sales-Performance.pbix
├── Furniture-Sales-Performance.vpax     # model export (tables, measures)
├── data/                                # 18 monthly files + product / store / image workbooks
├── scripts/                             # figure check, chart, image generator
├── assets/                              # GIF, page images, report PDF, product images, icons
└── docs/                                # design plan and notes
```

</details>
