"""Validate the CSV tables and write a Markdown report to data/reports.

Two kinds of checks are run:
- Integrity: rules that must always hold (keys, relationships, valid ranges).
- Quality: defects that are expected in raw data and must be gone after cleaning.

Usage:
    python src/validate_data.py                     # raw data, quality issues are reported
    python src/validate_data.py --stage processed   # cleaned data, quality issues fail the run
"""
import argparse
import sys

import pandas as pd

import config as cfg

EXPECTED_COLUMNS = {
    "customers": ["customer_id", "customer_name", "gender", "age_group", "customer_segment",
                  "city", "region", "registration_date"],
    "products": ["product_id", "product_name", "category", "subcategory", "unit_cost", "selling_price"],
    "orders": ["order_id", "customer_id", "order_date", "order_status", "payment_method",
               "shipping_region", "shipping_cost", "discount_amount"],
    "order_items": ["order_item_id", "order_id", "product_id", "quantity", "unit_price", "unit_cost"],
}
ISO_DATE = r"\d{4}-\d{2}-\d{2}"
PRICE_TOLERANCE = 0.05  # unit_price may differ from the current list price by up to 5%


def load_tables(folder):
    return {t: pd.read_csv(folder / f"{t}.csv") for t in cfg.TABLES}


def parse_dates(values):
    """Parse ISO dates and the DD/MM/YYYY variant found in the raw export."""
    iso = pd.to_datetime(values, format="%Y-%m-%d", errors="coerce")
    return iso.fillna(pd.to_datetime(values, format="%d/%m/%Y", errors="coerce"))


def validate(tables):
    """Return a DataFrame with one row per check: kind, check, affected rows."""
    results = []

    def add(kind, check, affected):
        results.append({"kind": kind, "check": check, "affected_rows": int(affected)})

    for name, expected in EXPECTED_COLUMNS.items():
        add("Integrity", f"{name}: required columns are present",
            len(set(expected) - set(tables[name].columns)))
    if any(r["affected_rows"] for r in results):
        return pd.DataFrame(results)

    # Duplicates first, so that the later counts refer to distinct records
    unique = {}
    for name, key in cfg.PRIMARY_KEYS.items():
        frame = tables[name]
        unique[name] = frame.drop_duplicates()
        add("Quality", f"{name}: exact duplicate rows", len(frame) - len(unique[name]))
        add("Integrity", f"{name}: {key} is never null", frame[key].isna().sum())
        add("Integrity", f"{name}: no {key} is shared by different records",
            unique[name][key].duplicated().sum())
    customers, products, orders, items = (unique[t] for t in cfg.TABLES)

    # Relationships
    add("Integrity", "orders.customer_id exists in customers",
        (~orders["customer_id"].isin(customers["customer_id"])).sum())
    add("Integrity", "order_items.order_id exists in orders",
        (~items["order_id"].isin(orders["order_id"])).sum())
    add("Integrity", "order_items.product_id exists in products",
        (~items["product_id"].isin(products["product_id"])).sum())
    add("Integrity", "every order has at least one item",
        (~orders["order_id"].isin(items["order_id"])).sum())
    add("Integrity", "a product appears only once per order",
        items.duplicated(["order_id", "product_id"]).sum())

    # Valid values and ranges
    order_date = parse_dates(orders["order_date"])
    registered = parse_dates(customers["registration_date"])
    add("Integrity", "order_date is a real date in 2025",
        (~order_date.between(cfg.START_DATE, cfg.END_DATE)).sum())
    add("Integrity", "registration_date is a real date", registered.isna().sum())
    joined = orders["customer_id"].map(pd.Series(registered.to_numpy(), index=customers["customer_id"]))
    add("Integrity", "no order is dated before the customer registered", (order_date < joined).sum())
    add("Integrity", "order_status is valid", (~orders["order_status"].isin(cfg.ORDER_STATUSES)).sum())
    add("Integrity", "customer_segment is valid", (~customers["customer_segment"].isin(cfg.SEGMENTS)).sum())
    add("Integrity", "customer region is valid", (~customers["region"].isin(cfg.REGIONS)).sum())
    add("Integrity", "quantity is a whole number of at least 1",
        ((items["quantity"] < 1) | (items["quantity"] % 1 != 0)).sum())
    add("Integrity", "prices and costs are positive",
        ((items["unit_price"] <= 0) | (items["unit_cost"] <= 0)).sum())
    add("Integrity", "product cost is below selling price",
        (products["unit_cost"] >= products["selling_price"]).sum())
    add("Integrity", "shipping_cost and discount_amount are never negative",
        ((orders["shipping_cost"] < 0) | (orders["discount_amount"] < 0)).sum())
    add("Integrity", "cancelled orders have no shipping cost",
        ((orders["order_status"] == "Cancelled") & (orders["shipping_cost"].fillna(0) != 0)).sum())
    gross = (items["quantity"] * items["unit_price"]).groupby(items["order_id"]).sum()
    add("Integrity", "discount is lower than the order value",
        (orders["discount_amount"].fillna(0) >= orders["order_id"].map(gross)).sum())

    # Quality
    for name, frame in unique.items():
        for column in EXPECTED_COLUMNS[name]:
            missing = frame[column].isna().sum()
            if missing:
                add("Quality", f"{name}.{column}: missing values", missing)
    add("Quality", "orders.order_date: not in YYYY-MM-DD format",
        (~orders["order_date"].astype(str).str.fullmatch(ISO_DATE)).sum())
    add("Quality", "orders.payment_method: non-standard text",
        (~orders["payment_method"].isin(cfg.PAYMENT_METHODS)).sum())
    pairs = {(region, city) for region, cities in cfg.REGION_CITIES.items() for city in cities}
    add("Quality", "customers.city: non-standard text",
        sum(pair not in pairs for pair in zip(customers["region"], customers["city"])))
    list_price = items["product_id"].map(products.set_index("product_id")["selling_price"])
    add("Quality", f"order_items.unit_price: more than {PRICE_TOLERANCE:.0%} away from list price",
        ((items["unit_price"] / list_price - 1).abs() > PRICE_TOLERANCE).sum())
    return pd.DataFrame(results)


def write_report(results, tables, stage, path):
    integrity = results[results["kind"] == "Integrity"]
    quality = results[results["kind"] == "Quality"]
    lines = [
        f"# Data Validation Report: {stage} data", "",
        "NexaTech Retail is a fictional company and this dataset is synthetic. "
        "This file is generated by `src/validate_data.py`.", "",
        "## Summary", "",
        f"- Integrity checks passed: **{(integrity['affected_rows'] == 0).sum()} of {len(integrity)}**",
        f"- Quality checks with rows to clean: **{(quality['affected_rows'] > 0).sum()} of {len(quality)}**",
        "", "## Row counts", "", "| Table | Rows |", "|---|---:|",
        *[f"| {name} | {len(frame):,} |" for name, frame in tables.items()],
        "", "## Integrity checks", "", "These rules must always hold.", "",
        "| Check | Rows violating | Result |", "|---|---:|---|",
        *[f"| {r.check} | {r.affected_rows:,} | {'PASS' if r.affected_rows == 0 else 'FAIL'} |"
          for r in integrity.itertuples()],
        "", "## Quality checks", "",
        "Counts exclude exact duplicate rows, except in the duplicate checks themselves.", "",
        "| Check | Rows affected | Result |", "|---|---:|---|",
        *[f"| {r.check} | {r.affected_rows:,} | {'PASS' if r.affected_rows == 0 else 'TO CLEAN'} |"
          for r in quality.itertuples()], ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stage", choices=["raw", "processed"], default="raw")
    stage = parser.parse_args().stage
    tables = load_tables(cfg.RAW_DIR if stage == "raw" else cfg.PROCESSED_DIR)
    results = validate(tables)
    path = cfg.REPORTS_DIR / f"validation_report_{stage}.md"
    write_report(results, tables, stage, path)

    issues = results[results["affected_rows"] > 0]
    failed = issues if stage == "processed" else issues[issues["kind"] == "Integrity"]
    print(issues.to_string(index=False) if len(issues) else "No issues found.")
    print(f"\n{len(results)} checks run, {len(failed)} failed. Report: {path}")
    return 1 if len(failed) else 0


if __name__ == "__main__":
    sys.exit(main())
