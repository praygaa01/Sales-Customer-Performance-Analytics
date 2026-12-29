-- Analytical queries for NexaTech Retail (fictional company, synthetic data).
-- Definitions: revenue = net_sales and profit = contribution_profit, Completed orders only.
-- Each query starts with "-- Qnn: name | question". src/database.py uses these headers to
-- run the queries one by one and save the results in reports/sql_results.
SET search_path TO nexatech;

-- Q01: headline_kpis | What are the main results of the year?
SELECT
    SUM(net_sales)                                                    AS total_revenue,
    SUM(contribution_profit)                                          AS total_profit,
    ROUND(SUM(contribution_profit) / SUM(net_sales), 4)               AS profit_margin,
    COUNT(DISTINCT order_id)                                          AS total_orders,
    ROUND(SUM(net_sales) / COUNT(DISTINCT order_id))                  AS average_order_value,
    COUNT(DISTINCT customer_id)                                       AS total_customers,
    SUM(quantity)                                                     AS total_quantity
FROM fact_sales
WHERE order_status = 'Completed';

-- Q02: largest_orders | Which ten completed orders were the largest?
SELECT o.order_id, o.order_date, c.customer_name, c.customer_segment, o.shipping_region,
       SUM(f.net_sales) AS order_revenue
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN fact_sales AS f ON f.order_id = o.order_id
WHERE o.order_status = 'Completed'
GROUP BY o.order_id, o.order_date, c.customer_name, c.customer_segment, o.shipping_region
ORDER BY order_revenue DESC, o.order_id
LIMIT 10;

-- Q03: monthly_growth | How do revenue and margin change from month to month? (LAG, running total)
WITH monthly AS (
    SELECT DATE_TRUNC('month', order_date)::DATE AS month,
           SUM(net_sales) AS revenue, SUM(contribution_profit) AS profit,
           COUNT(DISTINCT order_id) AS orders
    FROM fact_sales
    WHERE order_status = 'Completed'
    GROUP BY 1
)
SELECT month, orders, revenue,
       ROUND(profit / revenue, 4)                                                     AS profit_margin,
       LAG(revenue) OVER (ORDER BY month)                                             AS previous_month_revenue,
       ROUND(revenue / LAG(revenue) OVER (ORDER BY month) - 1, 4)                     AS revenue_growth,
       SUM(revenue) OVER (ORDER BY month)                                             AS revenue_year_to_date,
       ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS three_month_average
FROM monthly
ORDER BY month;

-- Q04: quarterly_performance | Which quarter performed best?
SELECT 'Q' || EXTRACT(QUARTER FROM order_date)::INT             AS quarter,
       SUM(net_sales)                                           AS revenue,
       ROUND(SUM(contribution_profit) / SUM(net_sales), 4)      AS profit_margin,
       COUNT(DISTINCT order_id)                                 AS orders,
       ROUND(SUM(net_sales) / COUNT(DISTINCT order_id))         AS average_order_value
FROM fact_sales
WHERE order_status = 'Completed'
GROUP BY 1
ORDER BY 1;

-- Q05: category_performance | Which categories earn revenue, and which earn margin?
SELECT p.category,
       SUM(f.net_sales)                                                     AS revenue,
       ROUND(SUM(f.net_sales) / SUM(SUM(f.net_sales)) OVER (), 4)           AS revenue_share,
       SUM(f.contribution_profit)                                           AS profit,
       ROUND(SUM(f.contribution_profit) / SUM(SUM(f.contribution_profit)) OVER (), 4) AS profit_share,
       ROUND(SUM(f.contribution_profit) / SUM(f.net_sales), 4)              AS profit_margin
FROM fact_sales AS f
JOIN dim_product AS p ON p.product_id = f.product_id
WHERE f.order_status = 'Completed'
GROUP BY p.category
ORDER BY revenue DESC;

-- Q06: top_products_per_category | Which three products lead each category by profit? (DENSE_RANK)
WITH ranked AS (
    SELECT p.category, p.product_name,
           SUM(f.net_sales) AS revenue, SUM(f.contribution_profit) AS profit,
           DENSE_RANK() OVER (PARTITION BY p.category ORDER BY SUM(f.contribution_profit) DESC) AS profit_rank
    FROM fact_sales AS f
    JOIN dim_product AS p ON p.product_id = f.product_id
    WHERE f.order_status = 'Completed'
    GROUP BY p.category, p.product_name
)
SELECT category, profit_rank, product_name, revenue, profit, ROUND(profit / revenue, 4) AS profit_margin
FROM ranked
WHERE profit_rank <= 3
ORDER BY category, profit_rank;

-- Q07: weak_products | Which products rank low on both profit and margin? (RANK, subquery)
SELECT product_name, category, profit, profit_margin, profit_rank, margin_rank
FROM (
    SELECT p.product_name, p.category,
           SUM(f.contribution_profit) AS profit,
           ROUND(SUM(f.contribution_profit) / SUM(f.net_sales), 4) AS profit_margin,
           RANK() OVER (ORDER BY SUM(f.contribution_profit)) AS profit_rank,
           RANK() OVER (ORDER BY SUM(f.contribution_profit) / SUM(f.net_sales)) AS margin_rank
    FROM fact_sales AS f
    JOIN dim_product AS p ON p.product_id = f.product_id
    WHERE f.order_status = 'Completed'
    GROUP BY p.product_name, p.category
) AS ranks
WHERE profit_rank <= 20 AND margin_rank <= 20
ORDER BY profit_rank;

-- Q08: products_above_average | Which products sell above the average product revenue? (HAVING, subquery)
SELECT p.product_name, p.category, SUM(f.net_sales) AS revenue
FROM fact_sales AS f
JOIN dim_product AS p ON p.product_id = f.product_id
WHERE f.order_status = 'Completed'
GROUP BY p.product_name, p.category
HAVING SUM(f.net_sales) > (
    SELECT SUM(net_sales) / COUNT(DISTINCT product_id) FROM fact_sales WHERE order_status = 'Completed'
)
ORDER BY revenue DESC;

-- Q09: regional_performance | Which regions contribute most, and what does delivery cost there?
SELECT f.shipping_region,
       SUM(f.net_sales)                                             AS revenue,
       ROUND(SUM(f.net_sales) / SUM(SUM(f.net_sales)) OVER (), 4)   AS revenue_share,
       COUNT(DISTINCT f.order_id)                                   AS orders,
       ROUND(SUM(f.net_sales) / COUNT(DISTINCT f.order_id))         AS average_order_value,
       ROUND(SUM(f.contribution_profit) / SUM(f.net_sales), 4)      AS profit_margin,
       ROUND(SUM(f.shipping_allocated) / SUM(f.net_sales), 4)       AS shipping_share_of_revenue
FROM fact_sales AS f
WHERE f.order_status = 'Completed'
GROUP BY f.shipping_region
ORDER BY revenue DESC;

-- Q10: discount_effect | How does profit margin change with discount depth? (CASE WHEN)
WITH order_totals AS (
    SELECT f.order_id,
           CASE WHEN c.customer_segment = 'Consumer' THEN 'Consumer' ELSE 'Business' END AS customer_group,
           SUM(f.gross_sales) AS gross, SUM(f.discount_allocated) AS discount,
           SUM(f.net_sales) AS revenue, SUM(f.contribution_profit) AS profit
    FROM fact_sales AS f
    JOIN customers AS c ON c.customer_id = f.customer_id
    WHERE f.order_status = 'Completed'
    GROUP BY f.order_id, c.customer_segment
)
SELECT customer_group,
       CASE
           WHEN discount = 0             THEN '1. No discount'
           WHEN discount / gross <= 0.05 THEN '2. Up to 5 percent'
           WHEN discount / gross <= 0.10 THEN '3. 5 to 10 percent'
           ELSE '4. Over 10 percent'
       END AS discount_band,
       COUNT(*) AS orders,
       SUM(revenue) AS revenue,
       ROUND(SUM(profit) / SUM(revenue), 4) AS profit_margin
FROM order_totals
GROUP BY customer_group, discount_band
ORDER BY customer_group, discount_band;

-- Q11: customer_segments | How do customer segments compare?
SELECT c.customer_segment,
       COUNT(DISTINCT f.customer_id)                                  AS customers,
       COUNT(DISTINCT f.order_id)                                     AS orders,
       SUM(f.net_sales)                                               AS revenue,
       ROUND(SUM(f.net_sales) / COUNT(DISTINCT f.order_id))           AS average_order_value,
       ROUND(SUM(f.net_sales) / COUNT(DISTINCT f.customer_id))        AS revenue_per_customer,
       ROUND(SUM(f.contribution_profit) / SUM(f.net_sales), 4)        AS profit_margin
FROM fact_sales AS f
JOIN customers AS c ON c.customer_id = f.customer_id
WHERE f.order_status = 'Completed'
GROUP BY c.customer_segment
ORDER BY revenue DESC;

-- Q12: repeat_customers | What share of customers buy again, by segment? (FILTER)
WITH per_customer AS (
    SELECT o.customer_id, c.customer_segment, COUNT(*) AS completed_orders
    FROM orders AS o
    JOIN customers AS c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'Completed'
    GROUP BY o.customer_id, c.customer_segment
)
SELECT COALESCE(customer_segment, 'All segments')                                AS customer_segment,
       COUNT(*)                                                                  AS customers,
       COUNT(*) FILTER (WHERE completed_orders >= 2)                             AS repeat_customers,
       ROUND(COUNT(*) FILTER (WHERE completed_orders >= 2)::NUMERIC / COUNT(*), 4) AS repeat_purchase_rate
FROM per_customer
GROUP BY ROLLUP (customer_segment)
ORDER BY customers DESC;

-- Q13: days_between_orders | How long do customers wait before the next order? (LEAD)
WITH next_orders AS (
    SELECT o.customer_id, c.customer_segment,
           LEAD(o.order_date) OVER (PARTITION BY o.customer_id ORDER BY o.order_date, o.order_id) - o.order_date
               AS days_to_next
    FROM orders AS o
    JOIN customers AS c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'Completed'
)
SELECT customer_segment, COUNT(*) AS repeat_intervals,
       ROUND(AVG(days_to_next), 1) AS average_days,
       PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY days_to_next) AS median_days
FROM next_orders
WHERE days_to_next IS NOT NULL
GROUP BY customer_segment
ORDER BY average_days;

-- Q14: new_and_returning | How many active customers are new each month?
SELECT DATE_TRUNC('month', f.order_date)::DATE AS month,
       COUNT(DISTINCT f.customer_id) AS active_customers,
       COUNT(DISTINCT f.customer_id) FILTER (
           WHERE d.customer_type = 'New in 2025'
             AND DATE_TRUNC('month', d.first_purchase_date) = DATE_TRUNC('month', f.order_date)) AS new_customers
FROM fact_sales AS f
JOIN dim_customer AS d ON d.customer_id = f.customer_id
WHERE f.order_status = 'Completed'
GROUP BY 1
ORDER BY 1;

-- Q15: rfm_segments | Which customer groups matter most, and which are at risk? (NTILE in dim_customer)
SELECT rfm_segment, COUNT(*) AS customers,
       ROUND(COUNT(*) / SUM(COUNT(*)) OVER (), 4)                       AS customer_share,
       SUM(rfm_monetary)                                                AS revenue,
       ROUND(SUM(rfm_monetary) / SUM(SUM(rfm_monetary)) OVER (), 4)     AS revenue_share,
       ROUND(AVG(rfm_frequency), 2)                                     AS average_orders,
       ROUND(AVG(rfm_recency_days), 0)                                  AS average_days_since_purchase
FROM dim_customer
WHERE rfm_segment <> 'No Completed Order'
GROUP BY rfm_segment
ORDER BY revenue DESC;

-- Q16: cancellations_by_payment | Which payment methods lose the most orders?
SELECT payment_method, COUNT(*) AS orders,
       SUM(CASE WHEN order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
       ROUND(AVG(CASE WHEN order_status = 'Cancelled' THEN 1.0 ELSE 0 END), 4) AS cancellation_rate
FROM orders
GROUP BY payment_method
ORDER BY cancellation_rate DESC;

-- Q17: returns_by_category | Which categories appear most often in returned orders?
SELECT p.category,
       COUNT(DISTINCT f.order_id) AS delivered_orders,
       COUNT(DISTINCT f.order_id) FILTER (WHERE f.order_status = 'Returned') AS returned_orders,
       ROUND(COUNT(DISTINCT f.order_id) FILTER (WHERE f.order_status = 'Returned')::NUMERIC
             / COUNT(DISTINCT f.order_id), 4) AS return_rate
FROM fact_sales AS f
JOIN dim_product AS p ON p.product_id = f.product_id
WHERE f.order_status <> 'Cancelled'
GROUP BY p.category
ORDER BY return_rate DESC;

-- Q18: loss_making_orders | Where do completed orders lose money?
WITH order_totals AS (
    SELECT f.order_id, r.region_group, SUM(f.net_sales) AS revenue, SUM(f.contribution_profit) AS profit
    FROM fact_sales AS f
    JOIN dim_region AS r ON r.region = f.shipping_region
    WHERE f.order_status = 'Completed'
    GROUP BY f.order_id, r.region_group
)
SELECT region_group, COUNT(*) AS orders,
       COUNT(*) FILTER (WHERE profit < 0) AS loss_making_orders,
       ROUND(COUNT(*) FILTER (WHERE profit < 0)::NUMERIC / COUNT(*), 4) AS loss_making_share,
       SUM(profit) FILTER (WHERE profit < 0) AS total_loss
FROM order_totals
GROUP BY region_group
ORDER BY region_group;
