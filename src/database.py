"""Build the PostgreSQL database, run the SQL files and compare the results with Python.

PostgreSQL is optional: Power BI can use the CSV files in data/powerbi instead.

Setup
1. Create an empty database called nexatech_retail (pgAdmin, or: createdb -U postgres nexatech_retail)
2. Copy .env.example to .env and enter your connection details
3. Run: python src/database.py

Everything is created in the schema "nexatech", which is dropped and rebuilt on every run.
"""
import os
import re
import sys

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.exc import OperationalError

import config as cfg
from analysis import build_tables, load_star

SQL_DIR = cfg.ROOT / "sql"
RESULTS_DIR = cfg.ROOT / "reports" / "sql_results"


def connect():
    load_dotenv(cfg.ROOT / ".env")
    return create_engine(URL.create(
        "postgresql+psycopg2", username=os.getenv("PGUSER", "postgres"), password=os.getenv("PGPASSWORD"),
        host=os.getenv("PGHOST", "localhost"), port=int(os.getenv("PGPORT", "5432")),
        database=os.getenv("PGDATABASE", "nexatech_retail")))


def read_sql_file(name):
    return (SQL_DIR / name).read_text(encoding="utf-8")


def build_database(engine):
    """Create the schema, load data/processed and create the views in one transaction."""
    with engine.begin() as connection:
        cursor = connection.connection.cursor()
        cursor.execute(read_sql_file("01_schema.sql"))
        cursor.execute(read_sql_file("02_create_tables.sql"))
        for table in cfg.TABLES:  # parents come before children
            with open(cfg.PROCESSED_DIR / f"{table}.csv", encoding="utf-8") as file:
                cursor.copy_expert(f"COPY nexatech.{table} FROM STDIN WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')", file)
        cursor.execute(read_sql_file("04_create_views.sql"))
        cursor.execute("ANALYZE nexatech.customers, nexatech.products, nexatech.orders, nexatech.order_items")


def run_query(engine, sql):
    with engine.connect() as connection:
        cursor = connection.connection.cursor()
        cursor.execute("SET search_path TO nexatech")
        cursor.execute(sql)
        frame = pd.DataFrame(cursor.fetchall(), columns=[c.name for c in cursor.description])
    for column in frame.columns:  # Decimal to number
        if frame[column].map(type).astype(str).str.contains("Decimal").any():
            frame[column] = frame[column].astype(float)
            if (frame[column].dropna() % 1 == 0).all():
                frame[column] = frame[column].astype("Int64")
    return frame


def analytical_queries():
    """Split the analytical file into {'q01_headline_kpis': sql, ...}."""
    parts = re.split(r"^-- (Q\d+): (\w+) \|.*$", read_sql_file("06_analytical_queries.sql"), flags=re.M)
    return {f"{parts[i].lower()}_{parts[i + 1]}": parts[i + 2].strip() for i in range(1, len(parts), 3)}


def compare_with_python(results):
    """Compare SQL results with the pandas results. Returns (check, passed) pairs."""
    tables = build_tables(load_star())
    kpis = tables["kpi_summary"]["value"]
    checks = []

    def same(label, sql, python, tolerance=0.0):
        difference = (pd.Series(list(sql), dtype=float) - pd.Series(list(python), dtype=float)).abs().max()
        checks.append((label, len(sql) == len(python) and difference <= tolerance))

    head = results["q01_headline_kpis"].iloc[0]
    for column in ("total_revenue", "total_profit", "total_orders", "total_customers", "total_quantity"):
        same(f"KPI {column}", [head[column]], [kpis[column]])
    same("Monthly revenue", results["q03_monthly_growth"]["revenue"], tables["monthly"]["revenue"])
    same("Monthly growth", results["q03_monthly_growth"]["revenue_growth"].iloc[1:],
         tables["monthly"]["revenue_growth"].iloc[1:], .0001)
    same("Category profit", results["q05_category_performance"]["profit"], tables["category"]["profit"])
    same("Regional revenue", results["q09_regional_performance"]["revenue"], tables["region"]["revenue"])
    discount = tables["discount_effect"].reset_index()
    same("Discount bands", results["q10_discount_effect"]["revenue"], discount["revenue"])
    same("Segment revenue", results["q11_customer_segments"]["revenue"], tables["customer_segment"]["revenue"])
    same("Repeat purchase rate", results["q12_repeat_customers"].query("customer_segment == 'All segments'")
         ["repeat_purchase_rate"], [kpis["repeat_purchase_rate"]], .0001)
    same("New customers", results["q14_new_and_returning"]["new_customers"], tables["monthly"]["new_customers"])
    same("RFM revenue", results["q15_rfm_segments"]["revenue"], tables["rfm_segment"]["revenue"])
    same("Cancellation rate", results["q16_cancellations_by_payment"]["cancellation_rate"],
         tables["cancellation_by_payment"]["rate"], .0001)
    same("Return rate", results["q17_returns_by_category"]["return_rate"], tables["return_by_category"]["rate"], .0001)
    return checks


def main():
    engine = connect()
    try:
        build_database(engine)
    except OperationalError as error:
        print(f"Could not connect to PostgreSQL:\n{error.orig}\nCheck .env and that the database exists. "
              "PostgreSQL is optional; Power BI can use data/powerbi/*.csv.")
        return 1
    print("Schema, tables, data and views created.")

    validation = run_query(engine, read_sql_file("05_data_validation.sql"))
    print("\n" + validation.to_string(index=False))

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, sql in analytical_queries().items():
        results[name] = run_query(engine, sql)
        results[name].to_csv(RESULTS_DIR / f"{name}.csv", index=False, lineterminator="\n")
    print(f"\n{len(results)} analytical queries saved in {RESULTS_DIR}")

    checks = compare_with_python(results)
    print("\nSQL compared with Python")
    for label, passed in checks:
        print(f"  {'OK      ' if passed else 'MISMATCH'} {label}")
    return int(validation["problem_rows"].sum() > 0 or not all(passed for _, passed in checks))


if __name__ == "__main__":
    sys.exit(main())
