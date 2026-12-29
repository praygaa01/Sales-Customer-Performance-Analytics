# Sales & Customer Performance Analytics

An end-to-end data analysis project for **NexaTech Retail**, a fictional electronics retailer in Indonesia. It turns raw order exports into a tested data model, SQL analysis and a Power BI report for management.

> **NexaTech Retail is fictional and the dataset is synthetic.** No real company, customer or transaction is included.

**Python (pandas, NumPy, Matplotlib, Seaborn) · PostgreSQL · Power BI · Excel · Git**

## The result in one minute

Sales grew towards the end of 2025, but each sale earned less. Protecting margin is worth more than any other opportunity in the data.

| Revenue | Profit | Margin | Orders | Average order | Customers |
|---:|---:|---:|---:|---:|---:|
| Rp 96.9 bn | Rp 14.1 bn | 14.6% | 22,127 | Rp 4.38 m | 8,309 |

![Monthly revenue and margin](reports/figures/01_monthly_revenue_margin.png)

## Key findings

1. **Margin fell from 15.9% in Q1 to 14.2% in Q4**, mainly because supplier costs rose faster than prices. Keeping the Q1 margin in the second half would have added about Rp 1.07 billion of profit.
2. **Laptops and smartphones bring 75% of revenue at margins below 12%.** Accessories earn 35.7%, but only 26% of device orders include one.
3. **Shipping explains the weak margin in Maluku & Papua** (11.5% against 15.0% in Java).
4. **Discounts above 10% cut consumer margin from 16.3% to 4.9%.**
5. **1,442 formerly frequent customers are at risk.** They spent Rp 17.4 billion in 2025.
6. **Cash on Delivery orders are cancelled twice as often** as bank transfer orders (16.3% against 8.0%).

Full text: [findings](reports/findings.md) · [recommendations, ranked by estimated profit](reports/recommendations.md) · [business analysis](reports/business_analysis.md)

## Dashboard preview

The report has six pages: Executive Overview, Sales Performance, Customer Analytics, Product Analytics, Regional Analytics, and Insights & Recommendations.

![Executive Overview](images/page_1.png)

| Sales Performance | Customer Analytics |
|---|---|
| ![Sales Performance](images/page_2.png) | ![Customer Analytics](images/page_3.png) |
| **Product Analytics** | **Regional Analytics** |
| ![Product Analytics](images/page_4.png) | ![Regional Analytics](images/page_5.png) |

![Insights and Recommendations](images/page_6.png)

**Open it:** download [`NexaTech_Sales_Analytics.pbix`](powerbi/NexaTech_Sales_Analytics.pbix) and open it with Power BI Desktop (free, Windows). The data is included. Right-click a product to drill through to its detail page.

More: [design](powerbi/dashboard_design.md) · [data model](powerbi/data_model.md) · [37 DAX measures](powerbi/dax_measures.md) · [build guide](powerbi/dashboard_guide.md)

## How it works

```mermaid
flowchart LR
    A[Raw CSV exports] --> B[Validation]
    B --> C[Cleaning in Python]
    C --> D[(PostgreSQL)]
    C --> E[Star schema CSV]
    D --> F[Power BI report]
    E --> F
    C --> G[Python analysis]
    D <-. results compared .-> G
    G --> H[Excel control totals]
    H -. check .-> F
```

Design decisions worth a look:

- **One definition of each metric** in Python, SQL and DAX. `src/database.py` compares SQL with Python automatically.
- **Discount and shipping are split over order lines** to the last rupiah, so profit by product, region and customer adds up to the same total.
- **Cleaning is verified against the truth.** The generator adds known errors to clean data, so tests can check whether cleaning really recovers it.

## Dataset

| Table | Rows (cleaned) | Content |
|---|---:|---|
| customers | 15,000 | Profile, segment, region, registration date |
| products | 60 | Category, current cost and price |
| orders | 25,000 | Date, status, payment, region, shipping, discount |
| order_items | 39,576 | Quantity, price and cost at the time of sale |

January to December 2025, in Indonesian Rupiah. Details: [data dictionary](docs/data_dictionary.md).

## Run the project

Tested with Python 3.13 on Linux. Packages are also available for Python 3.14 on Windows. PostgreSQL is optional.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

.venv\Scripts\python.exe src\generate_data.py                    # 1. raw data
.venv\Scripts\python.exe src\validate_data.py                    # 2. check raw data
.venv\Scripts\python.exe src\data_cleaning.py                    # 3. clean, build star schema
.venv\Scripts\python.exe src\validate_data.py --stage processed  # 4. check cleaned data
.venv\Scripts\python.exe src\analysis.py                         # 5. tables and charts
.venv\Scripts\python.exe src\export_control_totals.py            # 6. Excel control file
.venv\Scripts\python.exe -m pytest                               # 7. tests
```

On macOS or Linux, use `.venv/bin/python` and forward slashes.

**With PostgreSQL:** create a database `nexatech_retail`, copy `.env.example` to `.env`, enter your password, and run `src\database.py`. It rebuilds the schema `nexatech`, loads the data, runs all queries and compares the results with Python. The files in `sql/` also run in order with `psql` from the project folder.

**Power BI:** open the `.pbix` file. The queries point to a local folder, so to refresh the data, change the file paths in **Transform data > Data source settings**. To build the report yourself, follow the [build guide](powerbi/dashboard_guide.md).

## Project structure

```
data/         raw/ exports, processed/ cleaned tables, powerbi/ star schema, reports/ data checks
notebooks/    01 inspection, 02 cleaning, 03 exploratory analysis
src/          generate, validate, clean, analyse, database, Excel export
sql/          01 schema, 02 tables, 03 load, 04 views, 05 validation, 06 analytical queries
powerbi/      report (.pbix), the same report as a text project (.pbip), data model, DAX, design, guide
images/       dashboard screenshots
reports/      findings, recommendations, business analysis, figures/, tables/, sql_results/, control_totals.xlsx
docs/         data dictionary, GitHub and publishing guide
tests/        data, cleaning, metric and Power BI documentation tests
```

## Status

| Part | Status |
|---|---|
| Data generation, validation, cleaning, analysis | Complete and tested |
| Notebooks | Executed without errors |
| SQL scripts and comparison with Python | Tested on PostgreSQL 16 |
| Power BI report (`.pbix`), 6 pages and a drill-through page | Complete; KPI, monthly and regional results match Python |
| Power Query code in the build guide (Option A) and PostgreSQL connection (Option B) | Written, not tested; the report uses the standard CSV import |

## Limitations

- Synthetic data: some patterns were designed, so the findings do not describe a real market.
- One year of data, so there is no year-over-year comparison and CLV relies on an assumed lifespan.
- Profit excludes salaries, marketing, payment fees and tax.
- Discount results are associations, not proof of cause.

More in the [business analysis](reports/business_analysis.md#18-project-limitations).
