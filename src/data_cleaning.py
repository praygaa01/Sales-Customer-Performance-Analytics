"""Clean the raw tables and build the star schema used by Power BI.

Outputs
- data/processed/*.csv   cleaned relational tables (also loaded into PostgreSQL)
- data/powerbi/*.csv     fact_sales plus three dimension tables
- data/reports/cleaning_log.csv   what was changed and how many rows were affected

Usage: python src/data_cleaning.py
"""
import numpy as np
import pandas as pd

import config as cfg
from validate_data import load_tables, parse_dates


# --------------------------------------------------------------------------
# Cleaning
# --------------------------------------------------------------------------
def clean_tables(raw):
    """Return cleaned copies of the four tables and a log of every rule applied."""
    log = []

    def note(table, column, rule, rows):
        log.append({"table": table, "column": column, "rule": rule, "rows_affected": int(rows)})

    tables = {}
    for name in cfg.TABLES:
        tables[name] = raw[name].drop_duplicates().reset_index(drop=True)
        note(name, "all", "Remove exact duplicate rows", len(raw[name]) - len(tables[name]))
    customers, products, orders, items = (tables[t] for t in cfg.TABLES)

    # Customers: standardise text, keep unknown attributes visible instead of guessing
    tidy = customers["city"].str.strip().str.title()
    note("customers", "city", "Trim spaces and apply title case", (tidy != customers["city"]).sum())
    customers["city"] = tidy
    for column in ("gender", "age_group"):
        note("customers", column, "Replace missing with 'Unknown'", customers[column].isna().sum())
        customers[column] = customers[column].fillna("Unknown")
    customers["registration_date"] = parse_dates(customers["registration_date"])

    # Orders
    iso = orders["order_date"].str.fullmatch(r"\d{4}-\d{2}-\d{2}")
    note("orders", "order_date", "Convert DD/MM/YYYY to a date", (~iso).sum())
    orders["order_date"] = parse_dates(orders["order_date"])

    standard = {m.lower(): m for m in cfg.PAYMENT_METHODS}
    tidy = orders["payment_method"].str.strip().str.lower().map(standard)
    note("orders", "payment_method", "Map to the standard label", (tidy != orders["payment_method"]).sum())
    orders["payment_method"] = tidy

    note("orders", "discount_amount", "Blank means no discount: set to 0", orders["discount_amount"].isna().sum())
    orders["discount_amount"] = orders["discount_amount"].fillna(0).astype("int64")

    missing_region = orders["shipping_region"].isna()
    home = orders["customer_id"].map(customers.set_index("customer_id")["region"])
    orders["shipping_region"] = orders["shipping_region"].fillna(home)
    note("orders", "shipping_region", "Fill with the customer's home region", missing_region.sum())

    # Order items: a price around ten times the list price has one zero too many
    ratio = items["unit_price"] / items["product_id"].map(products.set_index("product_id")["selling_price"])
    wrong = ratio.between(9, 11)
    items.loc[wrong, "unit_price"] = items.loc[wrong, "unit_price"] // 10
    note("order_items", "unit_price", "Divide by 10 where price is ~10x the list price", wrong.sum())

    # Shipping cost: use the median of dispatched orders with the same region, main product and size
    missing_cost = orders["shipping_cost"].isna()
    main = items.assign(value=items["quantity"] * items["unit_price"]).sort_values("value", ascending=False)
    main = main.drop_duplicates("order_id").merge(products[["product_id", "subcategory"]], on="product_id")
    keys = orders[["order_id", "shipping_region", "shipping_cost"]].merge(
        main[["order_id", "subcategory", "quantity"]], on="order_id", how="left")
    keys["size"] = pd.cut(keys["quantity"], [0, 1, 2, 5, np.inf], labels=False)
    keys.loc[orders["order_status"] == "Cancelled", "shipping_cost"] = np.nan  # zero by definition
    estimate = keys.groupby(["shipping_region", "subcategory", "size"])["shipping_cost"].transform("median")
    estimate = estimate.fillna(keys.groupby("shipping_region")["shipping_cost"].transform("median"))
    orders["shipping_cost"] = orders["shipping_cost"].fillna((estimate / 500).round() * 500).astype("int64")
    note("orders", "shipping_cost", "Median of similar deliveries (region, subcategory, quantity)", missing_cost.sum())

    orders["is_region_imputed"] = missing_region.astype(int)
    orders["is_shipping_cost_imputed"] = missing_cost.astype(int)
    return tables, pd.DataFrame(log)


# --------------------------------------------------------------------------
# Star schema
# --------------------------------------------------------------------------
def allocate(amount, weight, group):
    """Split a whole-rupiah order amount over its lines in proportion to `weight`.

    Shares are rounded down, then the leftover rupiah go to the lines with the largest
    remainders, so that the lines always add up to the order amount exactly.
    """
    total = weight.groupby(group).transform("sum")
    share, remainder = (amount * weight) // total, (amount * weight) % total
    left = amount - share.groupby(group).transform("sum")
    order = pd.DataFrame({"g": group, "r": -remainder, "i": np.arange(len(group))}).sort_values(["g", "r", "i"])
    rank = (order.groupby("g").cumcount() + 1).reindex(group.index)
    return share + (rank <= left).astype("int64")


def build_fact_sales(tables):
    """One row per order line, with order-level discount and shipping allocated to lines."""
    fact = tables["order_items"].merge(tables["orders"], on="order_id", validate="many_to_one")
    fact = fact.sort_values("order_item_id").reset_index(drop=True)
    fact["gross_sales"] = fact["quantity"] * fact["unit_price"]
    fact["discount_allocated"] = allocate(fact["discount_amount"], fact["gross_sales"], fact["order_id"])
    fact["shipping_allocated"] = allocate(fact["shipping_cost"], fact["gross_sales"], fact["order_id"])
    fact["net_sales"] = fact["gross_sales"] - fact["discount_allocated"]
    fact["cogs"] = fact["quantity"] * fact["unit_cost"]
    fact["contribution_profit"] = fact["net_sales"] - fact["cogs"] - fact["shipping_allocated"]
    return fact[["order_item_id", "order_id", "order_date", "customer_id", "product_id", "shipping_region",
                 "order_status", "payment_method", "quantity", "unit_price", "unit_cost", "gross_sales",
                 "discount_allocated", "net_sales", "cogs", "shipping_allocated", "contribution_profit"]]


def ntile(frame, by, n=5):
    """Same result as SQL NTILE(n) OVER (ORDER BY by): larger groups come first."""
    order = frame.sort_values(by).index
    sizes = np.full(n, len(frame) // n) + (np.arange(n) < len(frame) % n)
    return pd.Series(np.repeat(np.arange(1, n + 1), sizes), index=order).reindex(frame.index)


def rfm_segment(r, f):
    if r >= 4 and f >= 4:
        return "Champions"
    if r >= 3 and f >= 3:
        return "Loyal"
    if r >= 4:
        return "Recent, Low Frequency"
    if f >= 3:
        return "At Risk"
    return "Inactive"


def build_dim_customer(tables, fact):
    """Customer attributes plus first purchase, customer type and RFM scores (completed orders)."""
    done = fact[fact["order_status"] == "Completed"]
    stats = done.groupby("customer_id").agg(
        first_purchase_date=("order_date", "min"), last_purchase_date=("order_date", "max"),
        rfm_frequency=("order_id", "nunique"), rfm_monetary=("net_sales", "sum")).reset_index()
    stats["r_score"] = ntile(stats, ["last_purchase_date", "customer_id"])
    stats["f_score"] = ntile(stats, ["rfm_frequency", "rfm_monetary", "customer_id"])
    stats["m_score"] = ntile(stats, ["rfm_monetary", "customer_id"])
    stats["rfm_recency_days"] = (pd.Timestamp(cfg.END_DATE) - stats["last_purchase_date"]).dt.days
    stats["rfm_segment"] = [rfm_segment(r, f) for r, f in zip(stats["r_score"], stats["f_score"])]

    dim = tables["customers"].rename(columns={"region": "home_region", "city": "home_city"}).copy()
    dim["customer_type"] = np.where(dim["registration_date"] >= cfg.START_DATE,
                                    "New in 2025", "Existing before 2025")
    dim = dim.merge(stats, on="customer_id", how="left")
    dim["rfm_segment"] = dim["rfm_segment"].fillna("No Completed Order")
    whole = ["rfm_recency_days", "rfm_frequency", "rfm_monetary", "r_score", "f_score", "m_score"]
    dim[whole] = dim[whole].astype("Int64")
    return dim[["customer_id", "customer_name", "gender", "age_group", "customer_segment", "home_city",
                "home_region", "registration_date", "customer_type", "first_purchase_date",
                "last_purchase_date", *whole, "rfm_segment"]]


def build_star_schema(tables):
    fact = build_fact_sales(tables)
    region = pd.DataFrame({"region": cfg.REGIONS})
    region["region_group"] = np.where(region["region"] == "Java", "Java", "Outside Java")
    region["region_sort"] = range(1, len(region) + 1)
    return {"fact_sales": fact, "dim_customer": build_dim_customer(tables, fact),
            "dim_product": tables["products"].copy(), "dim_region": region}


def save(frames, folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, frame in frames.items():
        frame.to_csv(folder / f"{name}.csv", index=False, encoding="utf-8",
                     lineterminator="\n", date_format="%Y-%m-%d")
        print(f"{name:<13} {len(frame):>7,} rows")


def main():
    tables, log = clean_tables(load_tables(cfg.RAW_DIR))
    print("Cleaned tables")
    save(tables, cfg.PROCESSED_DIR)
    print("\nPower BI star schema")
    save(build_star_schema(tables), cfg.POWERBI_DATA_DIR)
    cfg.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    log.to_csv(cfg.REPORTS_DIR / "cleaning_log.csv", index=False, lineterminator="\n")
    print("\n" + log.to_string(index=False))


if __name__ == "__main__":
    main()
