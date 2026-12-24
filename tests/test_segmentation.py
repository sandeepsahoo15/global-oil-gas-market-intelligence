import pandas as pd
import pytest

import oil_data
import run_sql
import segmentation as seg


def make_countries():
    """Three kinds of made-up producer, two of each, plus one new one."""
    paths = {
        "Up A": (50, 90, 100), "Up B": (45, 80, 85),
        "Slip A": (10, 7, 6), "Slip B": (12, 8, 7),
        "Gone A": (9, 1.5, 0.5), "Gone B": (8, 1.2, 0.3),
        "New": (None, None, 5),
    }
    rows = [
        {"country": name, "year": year, "row_type": "country", "region": "X", "oil_production_kbd": value}
        for name, values in paths.items()
        for year, value in zip((1990, 2015, 2025), values)
    ]
    return pd.DataFrame(rows)


def test_facts_are_measured_correctly():
    facts = seg.producer_facts(make_countries())
    assert facts.loc["Slip A", "pct_of_peak"] == pytest.approx(60)
    assert facts.loc["Slip A", "growth_pct_a_year"] == pytest.approx(((6 / 7) ** 0.1 - 1) * 100)


def test_similar_countries_get_the_same_group():
    groups = seg.add_groups(seg.producer_facts(make_countries()))["group"]
    assert groups["Up A"] == groups["Up B"] == "Growing or steady"
    assert groups["Slip A"] == groups["Slip B"] == "Past peak"
    assert groups["Gone A"] == groups["Gone B"] == "Far below peak"
    assert groups["New"] == seg.NEW_PRODUCER


def test_every_query_is_found_once():
    queries = run_sql.read_queries()
    assert [name[:2] for name in queries] == [f"{number:02d}" for number in range(1, 23)]
    text = "".join(path.read_text(encoding="utf-8") for path in (oil_data.ROOT / "sql").glob("0[3-9]_*.sql"))
    assert text.count("-- @name:") == len(queries)
