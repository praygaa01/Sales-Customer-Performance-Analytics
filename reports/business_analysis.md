# Business Analysis

**NexaTech Retail is a fictional company and all data is synthetic.** This document describes the project from the business side.

## 1. Project overview

An end-to-end analysis of one year of sales. It covers data generation, cleaning, analysis in Python and PostgreSQL, and a Power BI report for management.

## 2. Business background

NexaTech Retail sells electronics online in Indonesia: 60 products in seven categories, delivered to six regions. It serves consumers, small businesses and corporate buyers. The company pays for delivery and runs regular online sale events.

## 3. Business problem

Sales are growing, but management has no single, trusted view of performance. Order, customer and product data sit in separate exports with quality issues. It is unclear which products, regions, customers and discounts create profit and which reduce it.

## 4. Business objectives

1. Give management one consistent definition of revenue, profit and orders.
2. Show where profit is made and lost, by product, region, customer and time.
3. Identify actions and rank them by financial effect.

## 5. Stakeholders

| Stakeholder | Needs | Main report page |
|---|---|---|
| CEO and management | Overall result and priorities | 1, 6 |
| Head of Sales | Trends, seasonality, order volume | 2 |
| Marketing and CRM | Segments, retention, discount effect | 3 |
| Category managers | Product and category profit | 4 |
| Logistics | Regional performance and shipping cost | 5 |
| Finance | Reconciled figures, clear definitions | 1, control totals |

## 6. Business questions

| Question | Answered in |
|---|---|
| How are sales and revenue performing? | Findings 1; SQL Q01-Q04; page 2 |
| Which products and categories generate the most profit? | Findings 2; Q05-Q08; page 4 |
| Which regions contribute most? | Findings 3; Q09; page 5 |
| How does customer behaviour change over time? | Findings 5; Q12-Q14; page 3 |
| How do customer segments perform? | Findings 5; Q11, Q15; page 3 |
| Do discounts and shipping affect profitability? | Findings 3 and 4; Q09, Q10, Q18 |
| Which areas need improvement? | `recommendations.md`; page 6 |

## 7. Functional requirements

| ID | Requirement |
|---|---|
| F1 | Show revenue, profit, orders, AOV, margin and customers for any selected period |
| F2 | Filter by date, region, category and customer segment on every analysis page |
| F3 | Compare months and show growth from the month before |
| F4 | Rank products by revenue, profit and margin |
| F5 | Separate new and returning customers, and show the repeat purchase rate |
| F6 | Report cancelled and returned orders without mixing them into revenue |
| F7 | Allow drill-through from a product to its details |

## 8. Non-functional requirements

| ID | Requirement | How it is met |
|---|---|---|
| N1 | Accuracy | Python, SQL and Excel control totals share one set of definitions; automated tests |
| N2 | Reproducibility | Fixed random seed, pinned package versions |
| N3 | Usability | One question per page, consistent layout, readable colors |
| N4 | Portability | Works from CSV files; PostgreSQL is optional |
| N5 | Security | Passwords only in `.env`, which is excluded from Git; no real personal data |
| N6 | Maintainability | Small scripts with one task each, documented rules |

## 9. KPI definitions

Only **Completed** orders count, unless stated otherwise.

| KPI | Definition |
|---|---|
| Revenue | quantity x unit price - discount |
| Profit | Revenue - product cost - shipping cost (contribution profit) |
| Profit margin | Profit / Revenue |
| Orders | Distinct order numbers |
| Average order value (AOV) | Revenue / Orders |
| Customers | Distinct customers with at least one Completed order |
| New customers | Registered in 2025, and first Completed purchase falls in the period |
| Returning customers | Active customers who are not new. Includes customers registered before 2025. |
| Repeat purchase rate | Customers with two or more orders / Customers |
| Simplified CLV | AOV x orders per customer x margin x 3 years (assumed) |
| Cancellation rate | Cancelled orders / all orders |
| Return rate | Returned orders / (Completed + Returned orders) |

Simplified CLV for 2025 is about **Rp 5.1 million** (Rp 1.70 million profit per active customer x 3). The three years are an assumption, because one year of data cannot show how long customers stay.

## 10. Dataset description

25,000 orders with 39,576 order lines, 15,000 registered customers and 60 products, from January to December 2025, in IDR. Four related tables: customers, products, orders, order_items.

## 11. Data dictionary

See `docs/data_dictionary.md` for source tables and `powerbi/data_model.md` for the star schema.

## 12. Data cleaning methodology

| Issue | Rows | Treatment |
|---|---:|---|
| Exact duplicates | 185 | Removed |
| Missing gender or age group | 350 | Labelled *Unknown* |
| Inconsistent city or payment text | 630 | Standardised |
| Dates as DD/MM/YYYY | 600 | Converted. Order numbers confirm the reading. |
| Blank discount | 900 | Set to 0 |
| Missing delivery region | 120 | Home region, flagged |
| Missing shipping cost | 100 | Median of similar deliveries, flagged |
| Price with an extra zero | 40 | Divided by 10 |

Large corporate orders are statistical outliers but real business, so they stay. Because the data is synthetic, the result can be compared with the true values: all prices, dates and payment methods were recovered, 95% of imputed regions were correct, and imputed shipping cost was 12% too low in total. That affects 0.4% of all shipping cost.

## 13. Exploratory data analysis

`notebooks/03_exploratory_analysis.ipynb`, with charts in `reports/figures/`.

## 14. SQL analysis

18 queries in `sql/06_analytical_queries.sql`, with results in `reports/sql_results/`. `src/database.py` compares them with the Python results.

## 15. Power BI dashboard design

`powerbi/dashboard_design.md` (layout and screenshots) and `powerbi/dashboard_guide.md` (steps). The report is `powerbi/NexaTech_Sales_Analytics.pbix`.

## 16. Key findings

`reports/findings.md`

## 17. Business recommendations

`reports/recommendations.md`

## 18. Project limitations

- **Synthetic data.** Patterns were partly designed, so the findings say nothing about a real market.
- **One year only.** There is no year-over-year comparison, and seasonality cannot be separated from growth.
- **Contribution profit.** Salaries, marketing, payment fees, rent and tax are missing.
- **Shipping is allocated by value, not weight,** because the source has no weight. For orders with several products, profit per product is an approximation.
- **Discount effects are associations.** There was no experiment.
- **Returns are treated as full returns** that go back to stock.
- **History before 2025 is missing,** so a customer registered earlier may be making a first purchase and still count as returning.

## 19. Future improvements

- Add 2024 data for year-over-year analysis and cohort retention.
- Add marketing cost to calculate acquisition cost and compare it with CLV.
- Add product weight for a precise shipping allocation.
- Run A/B tests for discount levels and win-back campaigns.
- Add targets, so that KPIs can be compared with a plan.
- Schedule the data refresh.
