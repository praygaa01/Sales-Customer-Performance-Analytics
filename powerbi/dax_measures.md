# DAX Measures

All measures for the NexaTech Retail report. Table and column names match `data/powerbi/*.csv` and the model in `data_model.md`.

> **Status: tested in Power BI Desktop (December 2026).** The KPI, monthly and regional results match the Python control totals in `reports/control_totals.xlsx`.

## Fast way: add all measures at once

1. Create the tables, the `Date` table and the relationships (see `data_model.md`).
2. **Home > Enter data**, name the table `_Measures`, click **Load**.
3. Open **DAX query view** (icon on the left), paste the content of `measures.dax` and click **Run**.
4. Compare the results with the *KPI Check* and *Monthly* sheets in `reports/control_totals.xlsx`.
5. Click **Update model with changes** to save all measures.
6. In Model view, hide the default column of `_Measures`, then set the formats listed below.

If the button is missing, update Power BI Desktop, or add the measures one by one with **New measure**: type `Name = formula`.

## Rules used in every measure

- **Revenue, profit and order KPIs count Completed orders only.** The filter uses `KEEPFILTERS`, so it combines with the order status slicer. If a user selects only *Cancelled*, these KPIs are blank. That is correct.
- **`DIVIDE`** returns blank instead of an error when the denominator is zero.
- **`ALLSELECTED` takes the whole dimension table**, not one column. Region is sorted by `region_sort`, and Power BI adds that sort column to the visual's filters. Removing the filter from `region` alone would make every share 100%.

## Core

### Total Revenue

Sales after discount for Completed orders.

```dax
Total Revenue = CALCULATE ( SUM ( fact_sales[net_sales] ), KEEPFILTERS ( fact_sales[order_status] = "Completed" ) )
```

**Use:** Main KPI card and most charts.  
**Format:** `"Rp" #,##0`

### Total Profit

Revenue less product cost and shipping cost. A contribution profit, before salaries, marketing and tax.

```dax
Total Profit = CALCULATE ( SUM ( fact_sales[contribution_profit] ), KEEPFILTERS ( fact_sales[order_status] = "Completed" ) )
```

**Use:** KPI card, category, product and region charts.  
**Format:** `"Rp" #,##0`

### Profit Margin

Profit as a share of revenue.

```dax
Profit Margin = DIVIDE ( [Total Profit], [Total Revenue] )
```

**Use:** KPI card, tables, conditional formatting.  
**Format:** `0.0%`

### Total Orders

Number of Completed orders. Distinct count, because the table has one row per order line.

```dax
Total Orders = CALCULATE ( DISTINCTCOUNT ( fact_sales[order_id] ), KEEPFILTERS ( fact_sales[order_status] = "Completed" ) )
```

**Use:** KPI card, order volume.  
**Format:** `#,##0`

### Total Customers

Customers with at least one Completed order in the selection.

```dax
Total Customers = CALCULATE ( DISTINCTCOUNT ( fact_sales[customer_id] ), KEEPFILTERS ( fact_sales[order_status] = "Completed" ) )
```

**Use:** KPI card. Do not add up monthly values: one customer can buy in several months.  
**Format:** `#,##0`

### Average Order Value

Average revenue per Completed order.

```dax
Average Order Value = DIVIDE ( [Total Revenue], [Total Orders] )
```

**Use:** KPI card, monthly line. In a product or category visual it means revenue of that item per order containing it.  
**Format:** `"Rp" #,##0`

### Total Quantity Sold

Units in Completed orders.

```dax
Total Quantity Sold = CALCULATE ( SUM ( fact_sales[quantity] ), KEEPFILTERS ( fact_sales[order_status] = "Completed" ) )
```

**Use:** Product page.  
**Format:** `#,##0`

## Cost and discount

### Gross Sales

Quantity x unit price, before discount.

```dax
Gross Sales = CALCULATE ( SUM ( fact_sales[gross_sales] ), KEEPFILTERS ( fact_sales[order_status] = "Completed" ) )
```

**Use:** Base for the discount rate.  
**Format:** `"Rp" #,##0`

### Total Discount

Discount given on Completed orders.

```dax
Total Discount = CALCULATE ( SUM ( fact_sales[discount_allocated] ), KEEPFILTERS ( fact_sales[order_status] = "Completed" ) )
```

**Use:** Tooltips and tables.  
**Format:** `"Rp" #,##0`

### Discount Rate

Discount as a share of gross sales.

```dax
Discount Rate = DIVIDE ( [Total Discount], [Gross Sales] )
```

**Use:** Tooltips and tables.  
**Format:** `0.0%`

### Total COGS

Quantity x unit cost at the time of sale.

```dax
Total COGS = CALCULATE ( SUM ( fact_sales[cogs] ), KEEPFILTERS ( fact_sales[order_status] = "Completed" ) )
```

**Use:** Profit reconciliation.  
**Format:** `"Rp" #,##0`

### Total Shipping Cost

Delivery cost paid by NexaTech on Completed orders.

```dax
Total Shipping Cost = CALCULATE ( SUM ( fact_sales[shipping_allocated] ), KEEPFILTERS ( fact_sales[order_status] = "Completed" ) )
```

**Use:** Regional page.  
**Format:** `"Rp" #,##0`

### Shipping % of Revenue

Delivery cost burden.

```dax
Shipping % of Revenue = DIVIDE ( [Total Shipping Cost], [Total Revenue] )
```

**Use:** Regional page KPI and table.  
**Format:** `0.0%`

## Time

### Previous Month Revenue

Revenue of the month before. Blank for January, because the data starts there, and blank when several months are selected.

```dax
Previous Month Revenue =
IF (
    HASONEVALUE ( 'Date'[Year Month] ),
    CALCULATE ( [Total Revenue], DATEADD ( 'Date'[Date], -1, MONTH ) )
)
```

**Use:** Tooltips and monthly tables.  
**Format:** `"Rp" #,##0`

### Revenue Growth %

Month-over-month revenue growth.

```dax
Revenue Growth % =
VAR PreviousRevenue = [Previous Month Revenue]
RETURN
    IF (
        NOT ISBLANK ( PreviousRevenue ),
        DIVIDE ( [Total Revenue] - PreviousRevenue, PreviousRevenue )
    )
```

**Use:** Use only in visuals with month on the axis.  
**Format:** `0.0%`

### Revenue YTD

Running revenue total since 1 January.

```dax
Revenue YTD = TOTALYTD ( [Total Revenue], 'Date'[Date] )
```

**Use:** Optional line on the sales page.  
**Format:** `"Rp" #,##0`

## Customers

### New Customers

Customers who registered in 2025 and made their first Completed purchase in the selected period.

```dax
New Customers =
VAR PeriodStart = MIN ( 'Date'[Date] )
VAR PeriodEnd = MAX ( 'Date'[Date] )
RETURN
    CALCULATE (
        [Total Customers],
        KEEPFILTERS ( dim_customer[customer_type] = "New in 2025" ),
        KEEPFILTERS (
            dim_customer[first_purchase_date] >= PeriodStart
                && dim_customer[first_purchase_date] <= PeriodEnd
        )
    )
```

**Use:** KPI card and monthly stacked columns. Use a continuous date range.  
**Format:** `#,##0`

### Returning Customers

Active customers who are not new in the period. Includes customers registered before 2025, whose earlier purchases are not in the data.

```dax
Returning Customers = [Total Customers] - [New Customers]
```

**Use:** KPI card and monthly stacked columns.  
**Format:** `#,##0`

### Repeat Customers

Customers with two or more Completed orders in the selection.

```dax
Repeat Customers =
COUNTROWS (
    FILTER ( VALUES ( fact_sales[customer_id] ), [Total Orders] >= 2 )
)
```

**Use:** Numerator of the repeat rate.  
**Format:** `#,##0`

### Repeat Purchase Rate

Share of customers who bought at least twice in the selection.

```dax
Repeat Purchase Rate = DIVIDE ( [Repeat Customers], [Total Customers] )
```

**Use:** KPI card. Compare equal periods only: a longer period always gives a higher rate.  
**Format:** `0.0%`

### Average Revenue per Customer

Revenue per active customer.

```dax
Average Revenue per Customer = DIVIDE ( [Total Revenue], [Total Customers] )
```

**Use:** KPI card, segment table.  
**Format:** `"Rp" #,##0`

### Orders per Customer

Purchase frequency.

```dax
Orders per Customer = DIVIDE ( [Total Orders], [Total Customers] )
```

**Use:** Segment table.  
**Format:** `0.00`

### Assumed Customer Lifespan (Years)

An assumption, not a result. One year of data cannot show how long customers stay.

```dax
Assumed Customer Lifespan (Years) = 3
```

**Use:** Change this value to test other scenarios. Show it next to the CLV card.  
**Format:** `#,##0`

### Customer Lifetime Value

Simplified CLV: yearly profit per active customer x assumed lifespan. No churn or discounting.

```dax
Customer Lifetime Value =
[Average Order Value] * [Orders per Customer] * [Profit Margin]
    * [Assumed Customer Lifespan (Years)]
```

**Use:** KPI card. Valid only when the full year is selected.  
**Format:** `"Rp" #,##0`

## Order status

### All Orders

Orders of every status.

```dax
All Orders = DISTINCTCOUNT ( fact_sales[order_id] )
```

**Use:** Orders by status chart.  
**Format:** `#,##0`

### Cancelled Orders

Orders cancelled before dispatch.

```dax
Cancelled Orders = CALCULATE ( [All Orders], KEEPFILTERS ( fact_sales[order_status] = "Cancelled" ) )
```

**Use:** Sales page.  
**Format:** `#,##0`

### Returned Orders

Orders returned and refunded in full.

```dax
Returned Orders = CALCULATE ( [All Orders], KEEPFILTERS ( fact_sales[order_status] = "Returned" ) )
```

**Use:** Sales page.  
**Format:** `#,##0`

### Cancellation Rate

Cancelled orders as a share of all orders.

```dax
Cancellation Rate = DIVIDE ( [Cancelled Orders], [All Orders] )
```

**Use:** KPI card.  
**Format:** `0.0%`

### Return Rate

Returned orders as a share of delivered orders (Completed + Returned).

```dax
Return Rate = DIVIDE ( [Returned Orders], [Total Orders] + [Returned Orders] )
```

**Use:** KPI card, category table.  
**Format:** `0.0%`

### Lost Shipping on Returns

Delivery cost spent on orders that came back. Not included in Total Profit.

```dax
Lost Shipping on Returns =
CALCULATE (
    SUM ( fact_sales[shipping_allocated] ),
    KEEPFILTERS ( fact_sales[order_status] = "Returned" )
)
```

**Use:** Insights page.  
**Format:** `"Rp" #,##0`

## Share and rank

### Region Revenue Share

A region's share of the revenue of all selected regions.

```dax
Region Revenue Share = DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], ALLSELECTED ( dim_region ) ) )
```

**Use:** Regional page.  
**Format:** `0.0%`

### Category Revenue Share

A category's (or product's) share of the revenue of all selected products.

```dax
Category Revenue Share = DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], ALLSELECTED ( dim_product ) ) )
```

**Use:** Product page.  
**Format:** `0.0%`

### Product Profit Rank

1 = the most profitable product in the selection.

```dax
Product Profit Rank =
IF (
    HASONEVALUE ( dim_product[product_id] ) && NOT ISBLANK ( [Total Profit] ),
    RANKX ( ALLSELECTED ( dim_product ), [Total Profit], , DESC, DENSE )
)
```

**Use:** Product table.  
**Format:** `#,##0`

## Insight text

### Selected Product

Product chosen through drill-through.

```dax
Selected Product = SELECTEDVALUE ( dim_product[product_name], "All products" )
```

**Use:** Card on the Product Detail page.  
**Format:** text

### Top Category

Category with the highest revenue.

```dax
Top Category =
CONCATENATEX (
    TOPN ( 1, VALUES ( dim_product[category] ), [Total Revenue], DESC ),
    dim_product[category], ", "
)
```

**Use:** Insights page card.  
**Format:** text

### Peak Month

Month with the highest revenue.

```dax
Peak Month =
CONCATENATEX (
    TOPN ( 1, VALUES ( 'Date'[Year Month] ), [Total Revenue], DESC ),
    'Date'[Year Month], ", "
)
```

**Use:** Insights page card.  
**Format:** text

### Lowest Margin Region

Region with the lowest profit margin.

```dax
Lowest Margin Region =
CONCATENATEX (
    TOPN (
        1,
        FILTER ( VALUES ( dim_region[region] ), NOT ISBLANK ( [Total Revenue] ) ),
        [Profit Margin], ASC
    ),
    dim_region[region], ", "
)
```

**Use:** Insights page card.  
**Format:** text
