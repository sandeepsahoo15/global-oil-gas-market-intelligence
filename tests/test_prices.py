import pandas as pd
import pytest

import prices


def test_brent_file_is_complete():
    brent = prices.load_brent()
    assert brent.index.tolist() == list(range(1987, 2026))
    assert brent.notna().all() and (brent > 0).all()


def test_yearly_changes_skip_the_partial_first_year():
    table = pd.DataFrame({"price": [50.0, 10.0, 20.0, 15.0]}, index=[1987, 1988, 1989, 1990])
    changes = prices.yearly_changes(table)["price"]
    assert changes.index.tolist() == [1989, 1990]
    assert changes.tolist() == pytest.approx([100, -25])
