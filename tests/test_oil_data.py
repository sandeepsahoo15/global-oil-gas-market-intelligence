import pandas as pd
import pytest

import oil_data


def make_raw(world=100.0):
    """A tiny file with the same traps as the real one."""
    values = [
        ("Algeria", "Africa", 1, 60.0),
        ("Other Africa", None, None, 40.0),
        ("Other Eastern Africa", None, None, 15.0),  # already inside Other Africa
        ("Total Africa", None, None, 100.0),
        ("Total World", None, None, world),
    ]
    rows = [
        dict(Country=c, Year=2020, Region=r, OPEC=o, OECD=o and 0, EU=o and 0, CIS=o and 0,
             Var=var, Value=v)
        for var in oil_data.VARIABLES
        for c, r, o, v in values
    ]
    return pd.DataFrame(rows)


def test_countries_add_up_to_world_without_double_counting():
    countries, totals = oil_data.clean(make_raw())
    oil_data.validate(countries, totals)
    assert set(countries["country"]) == {"Algeria", "Other Africa"}
    assert set(countries["region"]) == {"Africa"}
    assert set(totals["country"]) == {"Total Africa", "Total World"}


def test_validate_rejects_rows_that_miss_the_total():
    with pytest.raises(ValueError, match="Total World"):
        oil_data.validate(*oil_data.clean(make_raw(world=130.0)))


def test_find_year_gaps():
    table = pd.DataFrame({"country": "Chad", "year": [1999, 2003], "oil_production_kbd": [1.0, 2.0]})
    assert oil_data.find_year_gaps(table, "oil_production_kbd") == {"Chad": [2000, 2001, 2002]}
