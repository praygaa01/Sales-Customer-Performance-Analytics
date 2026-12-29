"""Check that every column and measure named in the Power BI files exists.

This does not run DAX. It catches wrong names in the documentation.
"""
import re

import pandas as pd
import pytest

import config as cfg

FOLDER = cfg.ROOT / "powerbi"
FILES = ["measures.dax", "dax_measures.md", "dashboard_design.md", "dashboard_guide.md", "data_model.md"]


def read(name):
    return (FOLDER / name).read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def columns():
    found = {p.stem: set(pd.read_csv(p, nrows=0).columns) for p in cfg.POWERBI_DATA_DIR.glob("*.csv")}
    date_code = re.search(r"Date =\nADDCOLUMNS.*?```", read("data_model.md"), re.S).group()
    found["Date"] = {"Date", *re.findall(r'^\s+"([^"]+)",', date_code, re.M)}
    return found


@pytest.fixture(scope="module")
def measures():
    return set(re.findall(r"MEASURE '_Measures'\[([^\]]+)\]", read("measures.dax")))


@pytest.mark.parametrize("name", FILES)
def test_columns_exist(name, columns):
    text = read(name)
    references = re.findall(r"\b((?:fact|dim)_\w+)\[([^\]]+)\]", text) + [("Date", c) for c in re.findall(r"'Date'\[([^\]]+)\]", text)]
    assert references
    assert [r for r in references if r[1] not in columns[r[0]]] == []


@pytest.mark.parametrize("name", ["measures.dax", "dax_measures.md", "dashboard_design.md"])
def test_measures_exist(name, measures):
    references = re.findall(r"(?<![\w'\]])\[([A-Z][^\]]+)\](?!\()", read(name))
    assert references
    assert set(references) - measures == set()


def test_documentation_lists_the_same_measures(measures):
    assert set(re.findall(r"^### (.+)$", read("dax_measures.md"), re.M)) == measures


def test_brackets_are_balanced():
    code = re.sub(r"//.*", "", read("measures.dax"))
    assert code.count("(") == code.count(")") and code.count("[") == code.count("]")


def test_power_query_covers_every_column(columns):
    guide = read("dashboard_guide.md")
    for table in ("fact_sales", "dim_customer", "dim_product", "dim_region"):
        block = re.search(rf'"{table}\.csv".*?```', guide, re.S).group()
        assert set(re.findall(r'\{"(\w+)",', block)) == columns[table]
