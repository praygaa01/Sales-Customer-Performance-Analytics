-- Relational tables with primary keys, foreign keys and business rules.
-- Amounts are whole Indonesian Rupiah, so BIGINT is exact and needs no decimals.
SET search_path TO nexatech;

CREATE TABLE customers (
    customer_id        TEXT PRIMARY KEY,
    customer_name      TEXT NOT NULL,
    gender             TEXT NOT NULL CHECK (gender IN ('Male', 'Female', 'Unknown')),
    age_group          TEXT NOT NULL,
    customer_segment   TEXT NOT NULL CHECK (customer_segment IN ('Consumer', 'Small Business', 'Corporate')),
    city               TEXT NOT NULL,
    region             TEXT NOT NULL,
    registration_date  DATE NOT NULL
);

CREATE TABLE products (
    product_id     TEXT PRIMARY KEY,
    product_name   TEXT NOT NULL UNIQUE,
    category       TEXT NOT NULL,
    subcategory    TEXT NOT NULL,
    unit_cost      BIGINT NOT NULL CHECK (unit_cost > 0),
    selling_price  BIGINT NOT NULL,
    CHECK (selling_price > unit_cost)
);

CREATE TABLE orders (
    order_id                  TEXT PRIMARY KEY,
    customer_id               TEXT NOT NULL REFERENCES customers (customer_id),
    order_date                DATE NOT NULL,
    order_status              TEXT NOT NULL CHECK (order_status IN ('Completed', 'Cancelled', 'Returned')),
    payment_method            TEXT NOT NULL,
    shipping_region           TEXT NOT NULL,
    shipping_cost             BIGINT NOT NULL CHECK (shipping_cost >= 0),
    discount_amount           BIGINT NOT NULL CHECK (discount_amount >= 0),
    is_region_imputed         SMALLINT NOT NULL DEFAULT 0,
    is_shipping_cost_imputed  SMALLINT NOT NULL DEFAULT 0
);

CREATE TABLE order_items (
    order_item_id  TEXT PRIMARY KEY,
    order_id       TEXT NOT NULL REFERENCES orders (order_id),
    product_id     TEXT NOT NULL REFERENCES products (product_id),
    quantity       INTEGER NOT NULL CHECK (quantity >= 1),
    unit_price     BIGINT NOT NULL CHECK (unit_price > 0),
    unit_cost      BIGINT NOT NULL CHECK (unit_cost > 0),
    UNIQUE (order_id, product_id)
);

-- PostgreSQL does not index foreign keys automatically
CREATE INDEX idx_orders_customer ON orders (customer_id);
CREATE INDEX idx_orders_date     ON orders (order_date);
CREATE INDEX idx_items_product   ON order_items (product_id);
