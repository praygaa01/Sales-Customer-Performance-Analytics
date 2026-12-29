-- Loads the cleaned CSV files with psql. Run it from the project root folder:
--   psql -U postgres -d nexatech_retail -f sql/03_load_data.sql
-- \copy reads files from your computer, so the server needs no access to the folder.
-- Without psql, use: python src/database.py
\set ON_ERROR_STOP on
SET client_encoding TO 'UTF8';
SET search_path TO nexatech;

\copy customers   FROM 'data/processed/customers.csv'   WITH (FORMAT csv, HEADER true)
\copy products    FROM 'data/processed/products.csv'    WITH (FORMAT csv, HEADER true)
\copy orders      FROM 'data/processed/orders.csv'      WITH (FORMAT csv, HEADER true)
\copy order_items FROM 'data/processed/order_items.csv' WITH (FORMAT csv, HEADER true)

ANALYZE;
