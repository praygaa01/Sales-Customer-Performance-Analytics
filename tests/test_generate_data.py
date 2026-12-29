"""Tests for the synthetic dataset and for the validation rules."""
import pandas as pd
import pytest

import config as cfg
from generate_data import build_clean_tables, inject_quality_issues
from validate_data import load_tables, validate


def affected(results, text):
    match = results[results["check"].str.contains(text, regex=False)]
    assert len(match) == 1, f"expected one check matching {text!r}"
    return match["affected_rows"].iloc[0]


def as_export(tables):
    """Dates as text, as they look after reading a CSV file."""
    out = {k: v.copy() for k, v in tables.items()}
    out["orders"]["order_date"] = out["orders"]["order_date"].dt.strftime("%Y-%m-%d")
    out["customers"]["registration_date"] = out["customers"]["registration_date"].dt.strftime("%Y-%m-%d")
    return out


def test_generation_is_reproducible(clean):
    for name, frame in build_clean_tables().items():
        pd.testing.assert_frame_equal(frame, clean[name])


def test_consistent_tables_pass_every_check(clean):
    results = validate(as_export(clean))
    assert results["affected_rows"].sum() == 0


def test_order_volume_is_in_scope(clean):
    assert 20_000 <= len(clean["orders"]) <= 30_000
    assert clean["orders"]["order_date"].dt.month.nunique() == 12


def test_margin_is_realistic(clean):
    done = clean["orders"].query("order_status == 'Completed'")
    items = clean["order_items"][clean["order_items"]["order_id"].isin(done["order_id"])]
    revenue = (items["quantity"] * items["unit_price"]).sum() - done["discount_amount"].sum()
    cogs = (items["quantity"] * items["unit_cost"]).sum()
    assert .08 < (revenue - cogs - done["shipping_cost"].sum()) / revenue < .25


def test_raw_files_match_the_generator(clean, tmp_path):
    raw, _ = inject_quality_issues(clean)
    saved = load_tables(cfg.RAW_DIR)
    for name, frame in raw.items():
        frame.to_csv(tmp_path / f"{name}.csv", index=False)
    for name, frame in load_tables(tmp_path).items():
        pd.testing.assert_frame_equal(frame, saved[name])


def test_validation_finds_exactly_the_injected_issues(clean):
    raw, _ = inject_quality_issues(clean)
    results = validate(raw)
    assert results.query("kind == 'Integrity'")["affected_rows"].sum() == 0
    expected = {
        "customers.gender: missing": 140, "customers.age_group: missing": 210,
        "customers.city: non-standard": 180, "orders.order_date: not in": 600,
        "orders.payment_method: non-standard": 450, "orders.shipping_region: missing": 120,
        "orders.shipping_cost: missing": 100, "orders.discount_amount: missing": 900,
        "orders: exact duplicate": 75, "order_items.unit_price: more than": 40,
        "order_items: exact duplicate": 110,
    }
    for text, rows in expected.items():
        assert affected(results, text) == rows
    assert results.query("kind == 'Quality'")["affected_rows"].sum() == sum(expected.values())


@pytest.mark.parametrize("table, column, value, check", [
    ("orders", "customer_id", "CUST-99999", "orders.customer_id exists"),
    ("order_items", "product_id", "PRD-999", "order_items.product_id exists"),
    ("order_items", "quantity", 0, "quantity is a whole number"),
    ("orders", "order_status", "Unknown", "order_status is valid"),
    ("orders", "order_date", "2024-12-31", "order_date is a real date"),
])
def test_validation_catches_broken_rows(clean, table, column, value, check):
    broken = as_export(clean)
    broken[table].loc[broken[table].index[0], column] = value
    assert affected(validate(broken), check) == 1
