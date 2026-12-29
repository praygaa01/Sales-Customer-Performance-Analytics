# Business Recommendations

**Fictional company, synthetic data.** The estimates are simple arithmetic on 2025 results and assume that customers do not change their behaviour. They show the relative size of each opportunity and are **not forecasts**. The calculation is in `insight_figures()` in `src/analysis.py`, and the results are in `reports/tables/insight_figures.csv`.

## Priorities

| # | Recommendation | Estimated profit per year | Effort | Owner |
|---|---|---:|---|---|
| 1 | Review prices when supplier costs change | up to Rp 1,070 million (second half only) | Medium | Pricing, Purchasing |
| 2 | Sell accessories with every device | Rp 228 million | Low | E-commerce, Marketing |
| 3 | Adjust delivery fees for heavy items to remote regions | up to Rp 118 million | Medium | Logistics |
| 4 | Win back At Risk customers | Rp 92 million | Low | CRM |
| 5 | Reduce Cash on Delivery cancellations | Rp 70 million | Low | Payments, Operations |
| 6 | Cap consumer discounts at 10% | Rp 28 million | Low | Marketing |

## 1. Review prices when supplier costs change

**Why:** margin fell from 15.9% in Q1 to 14.0% in the second half because costs rose faster than prices. At the Q1 margin, the second half would have earned about Rp 1.07 billion more.

**Do:** check cost and price every month, starting with laptops and smartphones. Set a minimum margin per category and renegotiate purchase prices for the five leading laptops.

**Caution:** the estimate assumes that volume stays the same after a price increase. Test price changes on a few products first.

**Track:** Profit Margin by month and category.

## 2. Sell accessories with every device

**Why:** only 26% of device orders include an accessory, although accessories earn a 35.7% margin. Raising this share by 10 points would add about 977 such orders and Rp 228 million of profit.

**Do:** offer bundles at checkout, such as a phone with a case and screen protector, or a laptop with a sleeve and mouse.

**Track:** share of device orders with an accessory; profit per order.

## 3. Adjust delivery fees for heavy items to remote regions

**Why:** shipping takes 4.0% of revenue in Maluku & Papua and 11.4% for Smart Home products there. If shipping cost the same share as in Java, profit would be Rp 118 million higher.

**Do:** introduce a minimum order value for free delivery, or a partial fee for heavy items. Ask carriers for a regional contract. Do not leave the region, because it is still profitable.

**Track:** Shipping % of Revenue and orders by region, to see whether fees reduce demand.

## 4. Win back At Risk customers

**Why:** 1,442 customers who bought often have been inactive for about six months. They spent Rp 17.4 billion in 2025. If 10% placed one average order, profit would rise by about Rp 92 million, before campaign costs.

**Do:** contact Corporate and Small Business accounts personally, and send consumers a reminder based on their last purchase. Keep a control group that receives nothing, so the true effect can be measured.

**Track:** number of At Risk customers; reactivation rate compared with the control group.

## 5. Reduce Cash on Delivery cancellations

**Why:** 16.3% of these orders are cancelled. Reaching the bank transfer rate of 8.0% would save about 167 orders and Rp 70 million of profit.

**Do:** confirm orders by message before dispatch, set a maximum order value, and offer a small benefit for paying by e-wallet or QRIS.

**Track:** Cancellation Rate by payment method.

## 6. Cap consumer discounts at 10%

**Why:** above 10%, margin falls to 4.9% and one order in four loses money. The gain is small today (Rp 28 million), but the rule protects margin if sale days grow.

**Do:** limit stacked vouchers. Before the next 11.11 and 12.12 sale, run a test with two discount levels to learn how much discount customers really need.

**Track:** Discount Rate and Profit Margin on sale days.

## Next step

Start with **1 and 2**. They have the largest effect and need no new system. Items 4, 5 and 6 are inexpensive tests that can run at the same time.
