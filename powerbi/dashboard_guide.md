# Power BI Implementation Guide

The finished report is `powerbi/NexaTech_Sales_Analytics.pbix`. This guide explains how to build the same report from the prepared data.

**Related files:** `data_model.md` (tables and relationships), `measures.dax` and `dax_measures.md` (measures), `dashboard_design.md` (exact positions and fields), `nexatech_theme.json` (colors), `../reports/control_totals.xlsx` (expected results).

Menu names follow the English version of Power BI Desktop and can differ slightly between monthly releases.

## Step 1. Import the data

Choose **one** option. Both give the same tables.

### Option A: CSV files (recommended to start)

1. **Home > Transform data** opens Power Query.
2. **Manage Parameters > New Parameter**: name `DataFolder`, type **Text**, current value (keep the last backslash):

   ```
   D:\Portofolio\Sales-Customer-Performance-Analytics\data\powerbi\
   ```

3. For each table: **New Source > Blank Query > Advanced Editor**, paste the code, and rename the query to the table name.

**fact_sales**

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "fact_sales.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Headers, {
        {"order_item_id", type text}, {"order_id", type text}, {"order_date", type date},
        {"customer_id", type text}, {"product_id", type text}, {"shipping_region", type text},
        {"order_status", type text}, {"payment_method", type text}, {"quantity", Int64.Type},
        {"unit_price", Int64.Type}, {"unit_cost", Int64.Type}, {"gross_sales", Int64.Type},
        {"discount_allocated", Int64.Type}, {"net_sales", Int64.Type}, {"cogs", Int64.Type},
        {"shipping_allocated", Int64.Type}, {"contribution_profit", Int64.Type}}, "en-US")
in
    Types
```

**dim_customer** (blank text becomes null before the types are set, because customers without a completed order have no purchase dates)

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_customer.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Types = Table.TransformColumnTypes(Nulls, {
        {"customer_id", type text}, {"customer_name", type text}, {"gender", type text},
        {"age_group", type text}, {"customer_segment", type text}, {"home_city", type text},
        {"home_region", type text}, {"registration_date", type date}, {"customer_type", type text},
        {"first_purchase_date", type date}, {"last_purchase_date", type date},
        {"rfm_recency_days", Int64.Type}, {"rfm_frequency", Int64.Type}, {"rfm_monetary", Int64.Type},
        {"r_score", Int64.Type}, {"f_score", Int64.Type}, {"m_score", Int64.Type},
        {"rfm_segment", type text}}, "en-US")
in
    Types
```

**dim_product**

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_product.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Headers, {
        {"product_id", type text}, {"product_name", type text}, {"category", type text},
        {"subcategory", type text}, {"unit_cost", Int64.Type}, {"selling_price", Int64.Type}}, "en-US")
in
    Types
```

**dim_region**

```powerquery
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_region.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Types = Table.TransformColumnTypes(Headers, {
        {"region", type text}, {"region_group", type text}, {"region_sort", Int64.Type}}, "en-US")
in
    Types
```

`"en-US"` fixes the way text is read as dates and numbers, so the result is the same on a computer with Indonesian regional settings.

### Option B: PostgreSQL

1. Build the database first with `python src/database.py`.
2. **Home > Get data > PostgreSQL database**. Server `localhost`, database `nexatech_retail`, mode **Import**.
3. Sign in with the **Database** option.
4. Tick the four views in schema `nexatech`: `fact_sales`, `dim_customer`, `dim_product`, `dim_region`.
5. Rename the queries so that they have no `nexatech` prefix.
6. Set amount, quantity and score columns to **Whole number** if they load as decimals.

## Step 2. Check the data in Power Query

The main cleaning was done in Python (see `../notebooks/02_data_cleaning.ipynb`). Power Query sets types and confirms the result:

1. **View > Column quality**, and change *Column profiling based on top 1000 rows* (status bar) to **entire data set**.
2. `fact_sales` must show 0% errors and 0% empty in every column.
3. `dim_customer` must show 0% errors. Empty values are expected only in the purchase dates and RFM columns of customers without a completed order.
4. Row counts must match the table in `data_model.md`.
5. **Close & Apply**.

## Step 3. Build the model

Follow `data_model.md`: turn off Auto date/time, create the `Date` table, mark it as a date table, set the sort columns, and create the four relationships. If Power BI detected a relationship by itself, check it against the list and delete any that is not there.

## Step 4. Add the measures

Follow the *Fast way* in `dax_measures.md`. Then format them: select a measure, and use **Measure tools > Format**. For Rupiah choose **Custom** and enter `"Rp" #,##0`.

**Check before you continue.** Put the KPI measures in a table visual without slicers and compare them with `control_totals.xlsx`.

| Measure | Expected |
|---|---:|
| Total Revenue | 96,908,228,000 |
| Total Profit | 14,113,823,000 |
| Profit Margin | 14.56% |
| Total Orders | 22,127 |
| Average Order Value | 4,379,637 |
| Total Customers | 8,309 |
| New Customers / Returning Customers | 3,211 / 5,098 |
| Repeat Purchase Rate | 61.81% |

| If the result is... | Check |
|---|---|
| Revenue about 109 billion | The status filter is missing: a column was used instead of the measure |
| Total Orders 39,576 or similar | Rows were counted instead of distinct orders |
| The same value for every region or category | The relationship is missing or points the wrong way |
| Previous Month Revenue always blank | `Date` is not marked as a date table, or the axis uses `fact_sales[order_date]` |

## Step 5. Build the pages

1. **View > Themes > Browse for themes**: choose `nexatech_theme.json`.
2. Create six pages named as in `dashboard_design.md`.
3. Build the header, slicers and KPI cards on page 1. Set each position in **Format > General > Properties**.
4. Duplicate page 1 for pages 2 to 5, so shared elements stay in the same place. Then replace the visuals.
5. Fields for every visual are listed in `dashboard_design.md`.

**Formatting**

- **Cards:** display units *Billions* for revenue and profit, *Millions* for AOV, *None* for counts.
- **Bar charts:** sort by value, data labels on, value axis off, gridlines off.
- **Top N:** in the Filters pane, set the product name filter type to *Top N* and use the measure given in the design file.
- **Matrix heatmaps:** Format > Cell elements > Background color, lowest `#EAF3FE`, highest `#257DE0`.
- **Revenue Growth:** Format > Columns > Color > *fx*: rule *less than 0* uses `#C62828`, otherwise `#257DE0`.
- **RFM charts:** add a visual filter to remove *No Completed Order*.
- **CLV card:** subtitle *Assumes a 3-year customer lifespan*.
- **Alt text:** Format > General > Alt text. Describe the message of each chart.

## Step 6. Slicers

1. Create the slicers on page 1.
2. **View > Sync slicers**: tick *Sync* and *Visible* for pages 1 to 5.
3. Add the order status slicer on page 2 only (see the reason in `dashboard_design.md`).
4. **Format > Edit interactions**: check that slicers filter every visual. New customers use full-year customer attributes, so use a continuous date range.

## Step 7. Drill-through

1. Add a page *Product Detail* and put `dim_product[product_name]` in the **Drill through** field.
2. Add the visuals listed in `dashboard_design.md`. Power BI adds the back button.
3. Right-click the page tab > **Hide**.

## Step 8. Insights page

Copy the text from `../reports/findings.md` and `../reports/recommendations.md`, shortened to 3 or 4 bullets per box. Add *Full year 2025. Fictional company, synthetic data.* at the bottom.

## Step 9. Final check

- [ ] KPIs match `control_totals.xlsx` with all slicers cleared
- [ ] Monthly, category and region values match the other sheets
- [ ] Selecting one region changes every visual on pages 1 to 5
- [ ] No visual shows an error, and no title is cut off
- [ ] Months run from January to December
- [ ] The report states that the data is synthetic

## Step 10. Save and publish

1. Save as `powerbi/NexaTech_Sales_Analytics.pbix`.
2. Take a screenshot of each page and save it as `images/page_1.png` to `images/page_6.png`.
3. Continue with `../docs/github_guide.md`, which also explains Power BI licensing and sharing.
