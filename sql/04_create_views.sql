-- Star schema for Power BI. Each view returns the same rows and columns as the CSV file
-- of the same name in data/powerbi, so the report works with either source.
SET search_path TO nexatech;

-- One row per order line. Order-level discount and shipping are split in proportion to
-- gross sales. Shares are rounded down, then the leftover rupiah go to the lines with the
-- largest remainders, so the lines always add up to the order amount.
CREATE OR REPLACE VIEW fact_sales AS
WITH lines AS (
    SELECT
        i.order_item_id, i.order_id, o.order_date, o.customer_id, i.product_id, o.shipping_region,
        o.order_status, o.payment_method, i.quantity, i.unit_price, i.unit_cost,
        i.quantity * i.unit_price AS gross_sales,
        i.quantity * i.unit_cost  AS cogs,
        o.discount_amount, o.shipping_cost,
        (SUM(i.quantity * i.unit_price) OVER (PARTITION BY i.order_id))::BIGINT AS order_gross
    FROM order_items AS i
    JOIN orders AS o ON o.order_id = i.order_id
),
shares AS (
    SELECT
        *,
        discount_amount * gross_sales / order_gross AS discount_floor,
        shipping_cost   * gross_sales / order_gross AS shipping_floor,
        ROW_NUMBER() OVER (PARTITION BY order_id
            ORDER BY MOD(discount_amount * gross_sales, order_gross) DESC, order_item_id) AS discount_rank,
        ROW_NUMBER() OVER (PARTITION BY order_id
            ORDER BY MOD(shipping_cost * gross_sales, order_gross) DESC, order_item_id) AS shipping_rank
    FROM lines
),
allocated AS (
    SELECT
        *,
        discount_floor + CASE WHEN discount_rank <= discount_amount
            - SUM(discount_floor) OVER (PARTITION BY order_id) THEN 1 ELSE 0 END AS discount_allocated,
        shipping_floor + CASE WHEN shipping_rank <= shipping_cost
            - SUM(shipping_floor) OVER (PARTITION BY order_id) THEN 1 ELSE 0 END AS shipping_allocated
    FROM shares
)
SELECT
    order_item_id, order_id, order_date, customer_id, product_id, shipping_region, order_status,
    payment_method, quantity, unit_price, unit_cost, gross_sales, discount_allocated,
    gross_sales - discount_allocated AS net_sales,
    cogs,
    shipping_allocated,
    gross_sales - discount_allocated - cogs - shipping_allocated AS contribution_profit
FROM allocated;

-- Customer attributes with first purchase, customer type and RFM scores (Completed orders)
CREATE OR REPLACE VIEW dim_customer AS
WITH stats AS (
    SELECT
        customer_id,
        MIN(order_date)          AS first_purchase_date,
        MAX(order_date)          AS last_purchase_date,
        COUNT(DISTINCT order_id) AS rfm_frequency,
        SUM(net_sales)::BIGINT   AS rfm_monetary
    FROM fact_sales
    WHERE order_status = 'Completed'
    GROUP BY customer_id
),
scores AS (
    SELECT
        *,
        DATE '2025-12-31' - last_purchase_date AS rfm_recency_days,
        NTILE(5) OVER (ORDER BY last_purchase_date, customer_id)          AS r_score,
        NTILE(5) OVER (ORDER BY rfm_frequency, rfm_monetary, customer_id) AS f_score,
        NTILE(5) OVER (ORDER BY rfm_monetary, customer_id)                AS m_score
    FROM stats
)
SELECT
    c.customer_id, c.customer_name, c.gender, c.age_group, c.customer_segment,
    c.city AS home_city, c.region AS home_region, c.registration_date,
    CASE WHEN c.registration_date >= DATE '2025-01-01'
         THEN 'New in 2025' ELSE 'Existing before 2025' END AS customer_type,
    s.first_purchase_date, s.last_purchase_date, s.rfm_recency_days, s.rfm_frequency, s.rfm_monetary,
    s.r_score, s.f_score, s.m_score,
    CASE
        WHEN s.customer_id IS NULL                THEN 'No Completed Order'
        WHEN s.r_score >= 4 AND s.f_score >= 4    THEN 'Champions'
        WHEN s.r_score >= 3 AND s.f_score >= 3    THEN 'Loyal'
        WHEN s.r_score >= 4                       THEN 'Recent, Low Frequency'
        WHEN s.f_score >= 3                       THEN 'At Risk'
        ELSE 'Inactive'
    END AS rfm_segment
FROM customers AS c
LEFT JOIN scores AS s ON s.customer_id = c.customer_id;

CREATE OR REPLACE VIEW dim_product AS
SELECT product_id, product_name, category, subcategory, unit_cost, selling_price
FROM products;

CREATE OR REPLACE VIEW dim_region AS
SELECT region, region_group, region_sort
FROM (VALUES
    ('Java', 'Java', 1),
    ('Sumatra', 'Outside Java', 2),
    ('Kalimantan', 'Outside Java', 3),
    ('Sulawesi', 'Outside Java', 4),
    ('Bali & Nusa Tenggara', 'Outside Java', 5),
    ('Maluku & Papua', 'Outside Java', 6)
) AS r (region, region_group, region_sort);
