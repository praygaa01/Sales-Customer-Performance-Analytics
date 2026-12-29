# Dashboard Design

Layout for a 16:9 page of **1280 x 720**. The pictures are screenshots of the finished report. The `wireframes` folder holds the first sketches, and some positions changed while building.

## Principles

- **One question per page.** The page subtitle states it.
- **Read from top to bottom:** slicers, KPI cards, then charts.
- **One color for one measure.** Blue is the default. Orange marks profit or a value that needs attention.
- **Bars start at zero** and are sorted by value. Months are in calendar order.
- **No pie charts and no charts with two value axes.** Both make comparison harder.
- **Amounts** use display units: billions for cards, millions for products.

## Shared elements

| Element | Setting |
|---|---|
| Header | Rectangle 0, 0, 1280 x 56, fill #1F3A5F. Text box with report and page name, white, Segoe UI Semibold 16 |
| Page background | #F3F5F8, transparency 0% |
| Visual background | White, rounded corners 5 px, border #C9D1DB |
| Theme | Import `powerbi/nexatech_theme.json` (View > Themes > Browse for themes) |
| Footer note | On page 6: "Fictional company, synthetic data" |

## Slicers

Date range, region, category and customer segment are on pages 1 to 5 and are **synced**. **Order status is on page 2 only**, because revenue and profit always mean Completed orders. On other pages this slicer could only make the KPIs blank.

Page 6 has no slicers. Its text describes the full year, so filtering would make the text and the cards disagree.

## Page 1: Executive Overview

**Question:** How is the business doing overall?

![Executive Overview](../images/page_1.png)

| Visual | Title | Fields | X | Y | Width | Height |
|---|---|---|---:|---:|---:|---:|
| Slicer | Date range | `'Date'[Date]`, style Between | 16 | 62 | 300 | 64 |
| Slicer | Region | `dim_region[region]`, Dropdown | 328 | 62 | 304 | 64 |
| Slicer | Category | `dim_product[category]`, Dropdown | 644 | 62 | 304 | 64 |
| Slicer | Customer segment | `dim_customer[customer_segment]`, Dropdown | 960 | 62 | 304 | 64 |
| Card (one visual) | Key figures | `[Total Revenue]`, `[Total Profit]`, `[Total Orders]`, `[Average Order Value]`, `[Profit Margin]`, `[Total Customers]` | 16 | 132 | 1248 | 84 |
| Column chart | Monthly Revenue Trend | X: `'Date'[Month]`; Y: `[Total Revenue]`; tooltip: `[Revenue Growth %]` | 16 | 228 | 618 | 232 |
| Clustered column chart | Revenue vs. Profit by Quarter | X: `'Date'[Quarter]`; Y: `[Total Revenue]`, `[Total Profit]` | 646 | 228 | 618 | 232 |
| Bar chart | Sales by Category | Y: `dim_product[category]`; X: `[Total Revenue]` | 16 | 472 | 408 | 232 |
| Bar chart | Sales by Region | Y: `dim_region[region]`; X: `[Total Revenue]` | 436 | 472 | 408 | 232 |
| Bar chart | Top 5 Products by Revenue | Y: `dim_product[product_name]`; X: `[Total Revenue]`; filter: Top 5 by `[Total Revenue]` | 856 | 472 | 408 | 232 |

## Page 2: Sales Performance

**Question:** When do sales grow or slow down, and why?

![Sales Performance](../images/page_2.png)

| Visual | Title | Fields | X | Y | Width | Height |
|---|---|---|---:|---:|---:|---:|
| Slicer | Date range | `'Date'[Date]`, style Between | 16 | 62 | 300 | 64 |
| Slicer | Region | `dim_region[region]`, Dropdown | 328 | 62 | 225 | 64 |
| Slicer | Category | `dim_product[category]`, Dropdown | 565 | 62 | 225 | 64 |
| Slicer | Customer segment | `dim_customer[customer_segment]`, Dropdown | 802 | 62 | 225 | 64 |
| Slicer | Order status | `fact_sales[order_status]`, Dropdown | 1039 | 62 | 225 | 64 |
| Card (one visual) | Key figures | `[Total Revenue]`, `[Total Orders]`, `[Average Order Value]`, `[Cancellation Rate]`, `[Return Rate]` | 16 | 132 | 1248 | 84 |
| Column chart | Monthly Revenue | X: `'Date'[Month]`; Y: `[Total Revenue]`; tooltip: `[Previous Month Revenue]` | 16 | 228 | 408 | 232 |
| Column chart | Monthly Revenue Growth | X: `'Date'[Month]`; Y: `[Revenue Growth %]`; red when below zero | 436 | 228 | 408 | 232 |
| Stacked column chart | Order Volume by Status | X: `'Date'[Month]`; Y: `[All Orders]`; legend: `fact_sales[order_status]` | 856 | 228 | 408 | 232 |
| Column chart | Quarterly Revenue | X: `'Date'[Quarter]`; Y: `[Total Revenue]` | 16 | 472 | 260 | 232 |
| Line chart | Average Order Value by Month | X: `'Date'[Month]`; Y: `[Average Order Value]` | 288 | 472 | 352 | 232 |
| Matrix | Revenue by Category and Region | Rows: `dim_product[category]`; columns: `dim_region[region]`; values: `[Total Revenue]` with background color scale | 652 | 472 | 612 | 232 |

## Page 3: Customer Analytics

**Question:** Who buys, who comes back, and who is at risk?

![Customer Analytics](../images/page_3.png)

| Visual | Title | Fields | X | Y | Width | Height |
|---|---|---|---:|---:|---:|---:|
| Slicer | Date range | `'Date'[Date]`, style Between | 16 | 62 | 300 | 64 |
| Slicer | Region | `dim_region[region]`, Dropdown | 328 | 62 | 304 | 64 |
| Slicer | Category | `dim_product[category]`, Dropdown | 644 | 62 | 304 | 64 |
| Slicer | Customer segment | `dim_customer[customer_segment]`, Dropdown | 960 | 62 | 304 | 64 |
| Card (one visual) | Key figures | `[Total Customers]`, `[New Customers]`, `[Returning Customers]`, `[Repeat Purchase Rate]`, `[Average Revenue per Customer]`, `[Customer Lifetime Value]` | 16 | 132 | 1248 | 84 |
| Stacked column chart | Active Customers: New and Returning | X: `'Date'[Month]`; Y: `[Returning Customers]`, `[New Customers]` | 16 | 228 | 618 | 232 |
| Table | Customer Segment Performance | `dim_customer[customer_segment]`, `[Total Customers]`, `[Total Revenue]`, `[Average Order Value]`, `[Orders per Customer]`, `[Repeat Purchase Rate]`, `[Profit Margin]` | 646 | 228 | 618 | 232 |
| Bar chart | Customers by RFM Segment | Y: `dim_customer[rfm_segment]`; X: `[Total Customers]` | 16 | 472 | 408 | 232 |
| Bar chart | Revenue by RFM Segment | Y: `dim_customer[rfm_segment]`; X: `[Total Revenue]` | 436 | 472 | 408 | 232 |
| Column chart | Revenue by Age Group | X: `dim_customer[age_group]`; Y: `[Total Revenue]` | 856 | 472 | 408 | 232 |

## Page 4: Product Analytics

**Question:** Which products earn money, and which do not?

![Product Analytics](../images/page_4.png)

| Visual | Title | Fields | X | Y | Width | Height |
|---|---|---|---:|---:|---:|---:|
| Slicer | Date range | `'Date'[Date]`, style Between | 16 | 62 | 300 | 64 |
| Slicer | Region | `dim_region[region]`, Dropdown | 328 | 62 | 304 | 64 |
| Slicer | Category | `dim_product[category]`, Dropdown | 644 | 62 | 304 | 64 |
| Slicer | Customer segment | `dim_customer[customer_segment]`, Dropdown | 960 | 62 | 304 | 64 |
| Card (one visual) | Key figures | `[Total Revenue]`, `[Total Profit]`, `[Profit Margin]`, `[Total Quantity Sold]`, `[Return Rate]` | 16 | 132 | 1248 | 84 |
| Bar chart | Top 10 Products by Profit | Y: `dim_product[product_name]`; X: `[Total Profit]`; filter: Top 10 by `[Total Profit]` | 16 | 228 | 408 | 284 |
| Bar chart | Bottom 10 Products by Profit | Y: `dim_product[product_name]`; X: `[Total Profit]`; filter: Bottom 10 by `[Total Profit]` | 436 | 228 | 408 | 284 |
| Bar chart | Profit Margin by Category | Y: `dim_product[category]`; X: `[Profit Margin]` | 856 | 228 | 408 | 284 |
| Table | Product Performance | `[Product Profit Rank]`, `dim_product[product_name]`, `dim_product[category]`, `[Total Revenue]`, `[Total Profit]`, `[Profit Margin]`, `[Total Quantity Sold]` | 16 | 524 | 828 | 180 |
| Scatter chart | Revenue and Margin by Product | Values: `dim_product[product_name]`; X: `[Total Revenue]`; Y: `[Profit Margin]` | 856 | 524 | 408 | 180 |

## Page 5: Regional Analytics

**Question:** Where is business strong, and what does delivery cost?

![Regional Analytics](../images/page_5.png)

| Visual | Title | Fields | X | Y | Width | Height |
|---|---|---|---:|---:|---:|---:|
| Slicer | Date range | `'Date'[Date]`, style Between | 16 | 62 | 300 | 64 |
| Slicer | Region | `dim_region[region]`, Dropdown | 328 | 62 | 304 | 64 |
| Slicer | Category | `dim_product[category]`, Dropdown | 644 | 62 | 304 | 64 |
| Slicer | Customer segment | `dim_customer[customer_segment]`, Dropdown | 960 | 62 | 304 | 64 |
| Card (one visual) | Key figures | `[Total Revenue]`, `[Total Profit]`, `[Total Orders]`, `[Average Order Value]`, `[Shipping % of Revenue]` | 16 | 132 | 1248 | 84 |
| Bar chart | Revenue by Region | Y: `dim_region[region]`; X: `[Total Revenue]` | 16 | 228 | 408 | 232 |
| Bar chart | Profit by Region | Y: `dim_region[region]`; X: `[Total Profit]` | 436 | 228 | 408 | 232 |
| Bar chart | Orders by Region | Y: `dim_region[region]`; X: `[Total Orders]` | 856 | 228 | 408 | 232 |
| Table | Regional Comparison | `dim_region[region]`, `[Total Revenue]`, `[Region Revenue Share]`, `[Average Order Value]`, `[Profit Margin]`, `[Shipping % of Revenue]` | 16 | 472 | 490 | 232 |
| Matrix | Profit Margin by Region and Category | Rows: `dim_region[region]`; columns: `dim_product[category]`; values: `[Profit Margin]` with background color scale | 518 | 472 | 746 | 232 |

## Page 6: Insights and Recommendations

**Question:** What did we learn, and what should we do?

![Insights and Recommendations](../images/page_6.png)

| Visual | Title | Fields | X | Y | Width | Height |
|---|---|---|---:|---:|---:|---:|
| Card (one visual) | Key figures | `[Top Category]`, `[Peak Month]`, `[Lowest Margin Region]`, `[Repeat Purchase Rate]`, `[Lost Shipping on Returns]` | 16 | 68 | 1248 | 92 |
| Text box | Key findings and trends | Text from reports/findings.md | 16 | 172 | 408 | 532 |
| Text box | Underperforming areas and risks | Text from reports/findings.md | 436 | 172 | 408 | 532 |
| Text box | Opportunities and actions | Text from reports/recommendations.md | 856 | 172 | 408 | 532 |

## Drill-through page: Product Detail

A hidden page. Users right-click a product in any chart and choose **Drill through > Product Detail**.

| Visual | Fields |
|---|---|
| Drill-through field | `dim_product[product_name]` |
| Card | `[Selected Product]`, `[Total Revenue]`, `[Total Profit]`, `[Profit Margin]`, `[Total Quantity Sold]`, `[Return Rate]` |
| Column chart | X: `'Date'[Month]`; Y: `[Total Revenue]` |
| Bar chart | Y: `dim_region[region]`; X: `[Profit Margin]` |
| Bar chart | Y: `dim_customer[customer_segment]`; X: `[Total Quantity Sold]` |
