# Data Model

## Star schema

```mermaid
erDiagram
    dim_customer ||--o{ fact_sales : customer_id
    dim_product  ||--o{ fact_sales : product_id
    dim_region   ||--o{ fact_sales : shipping_region
    Date         ||--o{ fact_sales : order_date
```

| Table | Grain | Rows | Source |
|---|---|---:|---|
| `fact_sales` | One product in one order | 39,576 | `data/powerbi/fact_sales.csv` or view `nexatech.fact_sales` |
| `dim_customer` | One customer | 15,000 | `dim_customer.csv` or view |
| `dim_product` | One product | 60 | `dim_product.csv` or view |
| `dim_region` | One delivery region | 6 | `dim_region.csv` or view |
| `Date` | One day of 2025 | 365 | DAX calculated table (below) |

**Why one fact table?** The source has `orders` and `order_items`. Joining them on the order line keeps the model simple: every filter flows one way, from a dimension to the fact. Order-level discount and shipping are already split over the lines, so totals by order, product and region all agree.

**Two regions exist.** `dim_region` is where the order was *delivered* and is used in all regional analysis, because it drives shipping cost. `dim_customer[home_region]` is where the customer lives. Use it only for customer profiles.

## Relationships

Create these in Model view. All are **one-to-many**, **single** cross-filter direction, **active**.

| From (one) | To (many) |
|---|---|
| `'Date'[Date]` | `fact_sales[order_date]` |
| `dim_customer[customer_id]` | `fact_sales[customer_id]` |
| `dim_product[product_id]` | `fact_sales[product_id]` |
| `dim_region[region]` | `fact_sales[shipping_region]` |

Do not connect `'Date'[Date]` to `dim_customer[registration_date]` or `dim_customer[first_purchase_date]`. That would create a second filter path. The *New Customers* measure handles those dates.

## Date table

**Modeling > New table**, then paste:

```dax
Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2025, 1, 1 ), DATE ( 2025, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & QUARTER ( [Date] ),
    "Month Number", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "MMM", "en-US" ),
    "Year Month", FORMAT ( [Date], "yyyy-MM" ),
    "Weekday Number", WEEKDAY ( [Date], 2 ),
    "Weekday", FORMAT ( [Date], "ddd", "en-US" )
)
```

Then:

1. Set the data type of `'Date'[Date]` to **Date**.
2. Right-click the table > **Mark as date table** > choose `Date`.
3. Select `Month` > **Sort by column** > `Month Number`. Do the same for `Weekday` with `Weekday Number`.
4. Select `dim_region[region]` > **Sort by column** > `region_sort`.
5. Turn off **File > Options > Current file > Data load > Auto date/time**.

## Columns

### fact_sales

| Column | Type | Meaning |
|---|---|---|
| `order_item_id` | text | Unique line code |
| `order_id` | text | Order code. Count it with `DISTINCTCOUNT`. |
| `order_date` | date | Order date |
| `customer_id`, `product_id`, `shipping_region` | text | Keys to the dimensions. Hide them in report view. |
| `order_status` | text | Completed, Cancelled, Returned |
| `payment_method` | text | Six methods |
| `quantity`, `unit_price`, `unit_cost` | whole number | At the time of sale |
| `gross_sales` | whole number | quantity x unit_price |
| `discount_allocated` | whole number | Share of the order discount |
| `net_sales` | whole number | gross_sales - discount_allocated |
| `cogs` | whole number | quantity x unit_cost |
| `shipping_allocated` | whole number | Share of the order's shipping cost |
| `contribution_profit` | whole number | net_sales - cogs - shipping_allocated |

Amount columns are filled for **every** status. Never drag them into a visual directly. Use the measures, which keep Completed orders only. Hiding the columns prevents mistakes.

### dim_customer

| Column | Type | Meaning |
|---|---|---|
| `customer_id`, `customer_name`, `gender`, `age_group`, `customer_segment` | text | Customer profile |
| `home_city`, `home_region` | text | Where the customer lives |
| `registration_date` | date | Account creation |
| `customer_type` | text | *New in 2025* (registered in 2025) or *Existing before 2025* |
| `first_purchase_date`, `last_purchase_date` | date | First and last Completed order. Blank if there is none. |
| `rfm_recency_days`, `rfm_frequency`, `rfm_monetary` | whole number | Days since last purchase on 31 Dec 2025, orders, revenue |
| `r_score`, `f_score`, `m_score` | whole number | 1 (low) to 5 (high), five equal groups |
| `rfm_segment` | text | See below |

RFM values describe the full year and **do not react to slicers**.

| Segment | Rule (checked in this order) |
|---|---|
| Champions | R 4-5 and F 4-5 |
| Loyal | R 3-5 and F 3-5 |
| Recent, Low Frequency | R 4-5 |
| At Risk | F 3-5 |
| Inactive | Everyone else with a Completed order |
| No Completed Order | Never completed an order in 2025 |

### dim_product and dim_region

`dim_product`: `product_id`, `product_name`, `category`, `subcategory`, `unit_cost`, `selling_price` (cost and price are current values; do not use them for revenue).

`dim_region`: `region`, `region_group` (Java or Outside Java), `region_sort`.
