"""The generator knows the true values, so cleaning can be checked against them."""
import pandas as pd
import pytest

import config as cfg
from analysis import completed, headline_kpis, monthly, sales_view, summarise
from data_cleaning import build_star_schema, clean_tables
from validate_data import load_tables, validate


@pytest.fixture(scope="module")
def cleaned():
    return clean_tables(load_tables(cfg.RAW_DIR))[0]


@pytest.fixture(scope="module")
def star(cleaned):
    return build_star_schema(cleaned)


def test_cleaned_tables_pass_every_check():
    assert validate(load_tables(cfg.PROCESSED_DIR))["affected_rows"].sum() == 0


def test_products_and_items_are_fully_recovered(clean, cleaned):
    for name in ("products", "order_items"):
        pd.testing.assert_frame_equal(cleaned[name], clean[name], check_dtype=False)


def test_orders_are_recovered_except_for_imputed_values(clean, cleaned):
    got, truth = cleaned["orders"], clean["orders"]
    exact = ["order_id", "customer_id", "order_date", "order_status", "payment_method", "discount_amount"]
    pd.testing.assert_frame_equal(got[exact], truth[exact], check_dtype=False)
    for column, flag in (("shipping_region", "is_region_imputed"), ("shipping_cost", "is_shipping_cost_imputed")):
        assert (got[column] == truth[column])[got[flag] == 0].all()


def test_imputed_values_are_close_to_the_truth(clean, cleaned):
    got, truth = cleaned["orders"], clean["orders"]
    region = got["is_region_imputed"] == 1
    assert (got["shipping_region"] == truth["shipping_region"])[region].mean() > .90
    cost = got["is_shipping_cost_imputed"] == 1
    error = got.loc[cost, "shipping_cost"].sum() / truth.loc[cost, "shipping_cost"].sum() - 1
    assert abs(error) < .20


def test_customers_are_recovered_except_for_unknown_labels(clean, cleaned):
    got, truth = cleaned["customers"], clean["customers"]
    for column in truth.columns:
        same = got[column].astype(str) == truth[column].astype(str)
        assert (same | (got[column] == "Unknown")).all(), column


def test_allocation_adds_up_to_every_order(cleaned, star):
    lines = star["fact_sales"].groupby("order_id")[["discount_allocated", "shipping_allocated"]].sum()
    orders = cleaned["orders"].set_index("order_id")
    assert (lines["discount_allocated"] == orders["discount_amount"]).all()
    assert (lines["shipping_allocated"] == orders["shipping_cost"]).all()


def test_financial_identities(star):
    f = star["fact_sales"]
    assert (f["gross_sales"] == f["quantity"] * f["unit_price"]).all()
    assert (f["cogs"] == f["quantity"] * f["unit_cost"]).all()
    assert (f["contribution_profit"] == f["gross_sales"] - f["discount_allocated"] - f["cogs"] - f["shipping_allocated"]).all()


def test_star_schema_keys(star):
    fact = star["fact_sales"]
    for dim, key, foreign in (("dim_customer", "customer_id", "customer_id"),
                              ("dim_product", "product_id", "product_id"), ("dim_region", "region", "shipping_region")):
        assert star[dim][key].is_unique
        assert fact[foreign].isin(star[dim][key]).all()


def test_breakdowns_add_up_to_the_headline(star):
    sales = sales_view(star)
    kpis = headline_kpis(sales)
    for by in ("month", "category", "product_name", "shipping_region", "customer_segment"):
        table = summarise(completed(sales), by)
        assert table["revenue"].sum() == kpis["total_revenue"]
        assert table["profit"].sum() == kpis["total_profit"]
    assert monthly(sales)["new_customers"].sum() == kpis["new_customers"]


def test_cancelled_and_returned_orders_are_excluded(star):
    f = star["fact_sales"]
    done = f[f["order_status"] == "Completed"]
    assert headline_kpis(sales_view(star))["total_revenue"] == done["net_sales"].sum() < f["net_sales"].sum()
