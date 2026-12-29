# Key Findings

**Fictional company, synthetic data.** The patterns below were partly designed into the data generator (see `docs/data_dictionary.md`). They show how the analysis works and are not evidence about the real Indonesian market.

Scope: Completed orders, January to December 2025, in Indonesian Rupiah (IDR). Profit is a contribution profit: revenue less product cost and shipping cost. Source tables: `reports/tables/`.

## Summary

NexaTech Retail earned **Rp 96.9 billion** in revenue and **Rp 14.1 billion** in profit, a margin of **14.6%**. Revenue grew strongly towards the end of the year, but margin fell from 15.9% in Q1 to 14.2% in Q4. **Protecting margin is worth more than any other opportunity found.**

| KPI | 2025 |
|---|---:|
| Revenue | Rp 96.91 billion |
| Profit | Rp 14.11 billion |
| Profit margin | 14.6% |
| Completed orders | 22,127 |
| Average order value | Rp 4.38 million |
| Active customers | 8,309 |
| Repeat purchase rate | 61.8% |
| Cancellation rate | 6.5% |
| Return rate | 5.3% |

## 1. Sales grew, but each sale earns less

- Q4 was the strongest quarter with Rp 29.7 billion, 31% of the year. December was the best month (Rp 11.1 billion). March was the third best (Rp 9.3 billion), driven by shopping before Eid al-Fitr, and April fell 39% after it.
- Margin dropped from **15.9% in Q1 to 13.7% in Q3** and recovered only to 14.2% in Q4.
- Product cost rose from 81.7% to 83.7% of gross sales between Q1 and Q3. With the Q1 category mix held constant, margin would still have fallen to 14.1% in Q3. So the main cause is **cost rising faster than prices**, and product mix is secondary.
- Had the second half kept the Q1 margin, profit would have been about **Rp 1.07 billion higher**.

![Monthly revenue and margin](figures/01_monthly_revenue_margin.png)

## 2. Laptops and phones bring revenue; small items bring margin

- Laptops & Computers and Smartphones & Tablets produce **75% of revenue** at margins below 12%.
- Accessories are 4% of revenue but **11% of profit**, with a 35.7% margin.
- Ten products generate 47% of profit. Five of them are Corvane laptops, a concentration risk if that supplier has problems.
- Only **26%** of orders with a phone, tablet or computer also include an accessory. When they do, the accessories add about Rp 234 thousand of profit per order.
- The gaming chair is the weakest product by profit (Rp 42 million). The Arkadion Console X sells well (Rp 2.7 billion) but has a margin of only 6.8%.

![Category revenue and margin](figures/02_category_revenue_margin.png)

## 3. Shipping cost erodes margin outside Java

- Java delivers 58% of revenue at the best margin, 15.0%.
- **Maluku & Papua has the lowest margin, 11.5%.** Shipping takes 4.0% of revenue there, compared with 0.6% in Java. This difference explains almost the whole margin gap.
- The problem is concentrated in heavy, low-value items. Smart Home products delivered to Maluku & Papua earn 9.4%, against 20.3% in Java.
- The region is small (3.6% of revenue), so the effect on the company is limited.

![Regional margin and shipping](figures/04_region_margin_shipping.png)

## 4. Deep discounts remove most of the margin

- Consumer orders without a discount earn 16.3%. With a discount above 10%, margin falls to **4.9%**, and 24% of those orders lose money.
- These deeply discounted orders had a *higher* margin before the discount (22.3%), so the discount and shipping explain the drop, not the products.
- On the four largest online sale days (9.9, 10.10, 11.11, 12.12), margin was 12.7% compared with 14.6% on other days. They brought 3.6% of orders.
- Deep discounts affect only 380 orders. The total amount is small today, but would grow if sale days become more important.
- **Limit:** the data cannot show whether a discount created an extra sale or only reduced the price of a sale that would have happened anyway.

![Margin by discount](figures/06_discount_margin.png)

## 5. A small group of customers carries the business

- Business customers (Corporate and Small Business) are 21% of buyers and **53% of revenue**. A Corporate order averages Rp 14.0 million, five times a Consumer order.
- The top 10% of customers bring 48% of revenue.
- **Champions** (recent and frequent buyers) are 22% of customers and 47% of revenue.
- **At Risk** customers used to buy often but have not ordered for 192 days on average. There are 1,442 of them, and they spent **Rp 17.4 billion** in 2025.
- New customers were 39% of active customers over the year.

![RFM segments](figures/09_rfm_segments.png)

## 6. Cash on Delivery and wearables lose the most orders

- **16.3% of Cash on Delivery orders are cancelled**, twice the rate of bank transfer (8.0%) and four times e-wallet and QRIS (about 4%). The cancelled orders were worth Rp 1.06 billion.
- Orders containing wearables are returned most often (8.6%, compared with 5.3% overall).
- Shipping spent on returned orders was Rp 54 million. It is not part of the profit figures above.

![Cancellations and returns](figures/10_cancellations_returns.png)

## What is not a problem

Only 309 completed orders (1.4%) lost money, with a combined loss of Rp 10.7 million. Management time is better spent on overall margin than on individual loss-making orders.

## Risks

| Risk | Evidence |
|---|---|
| Continued cost increases | Product cost share up 2.0 points from Q1 to Q3 |
| Dependence on low-margin categories | 75% of revenue below 12% margin |
| Supplier concentration | Five of the ten most profitable products share one brand |
| Loss of valuable customers | 1,442 At Risk customers, 18% of revenue |
| Seasonality | Q4 is 31% of revenue, so stock or delivery problems then are costly |
