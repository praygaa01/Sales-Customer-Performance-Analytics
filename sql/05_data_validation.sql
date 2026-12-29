-- One result set: every check should return 0 problem rows.
SET search_path TO nexatech;

SELECT 'orders without items' AS check_name, COUNT(*) AS problem_rows
FROM orders AS o
WHERE NOT EXISTS (SELECT 1 FROM order_items AS i WHERE i.order_id = o.order_id)
UNION ALL
SELECT 'orders dated outside 2025', COUNT(*)
FROM orders WHERE order_date NOT BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'
UNION ALL
SELECT 'orders dated before the customer registered', COUNT(*)
FROM orders AS o JOIN customers AS c USING (customer_id) WHERE o.order_date < c.registration_date
UNION ALL
SELECT 'cancelled orders with a shipping cost', COUNT(*)
FROM orders WHERE order_status = 'Cancelled' AND shipping_cost <> 0
UNION ALL
SELECT 'unit price more than 5 percent from list price', COUNT(*)
FROM order_items AS i JOIN products AS p USING (product_id)
WHERE ABS(i.unit_price::NUMERIC / p.selling_price - 1) > 0.05
UNION ALL
SELECT 'orders where the discount is not below the order value', COUNT(*)
FROM (
    SELECT o.order_id
    FROM orders AS o JOIN order_items AS i USING (order_id)
    GROUP BY o.order_id, o.discount_amount
    HAVING o.discount_amount >= SUM(i.quantity * i.unit_price)
) AS bad_discount
UNION ALL
SELECT 'orders where allocated amounts do not add up', COUNT(*)
FROM (
    SELECT o.order_id
    FROM orders AS o JOIN fact_sales AS f USING (order_id)
    GROUP BY o.order_id, o.discount_amount, o.shipping_cost
    HAVING SUM(f.discount_allocated) <> o.discount_amount OR SUM(f.shipping_allocated) <> o.shipping_cost
) AS bad_allocation
UNION ALL
SELECT 'fact rows lost or duplicated by joins',
       ABS((SELECT COUNT(*) FROM fact_sales) - (SELECT COUNT(*) FROM order_items))
UNION ALL
SELECT 'delivery regions missing from dim_region', COUNT(*)
FROM orders WHERE shipping_region NOT IN (SELECT region FROM dim_region);
