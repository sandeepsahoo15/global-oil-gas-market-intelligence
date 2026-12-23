import numpy as np
import pandas as pd
import pytest

import forecasting as fc


def test_methods_on_a_straight_line():
    history = np.arange(10.0, 30.0)  # rises by 1 each year, ends at 29
    assert fc.no_change(history, 2) == pytest.approx([29, 29])
    assert fc.drift(history, 2) == pytest.approx([30, 31])
    assert fc.linear_trend(history, 2) == pytest.approx([30, 31])


def test_error_metrics():
    result = fc.error_metrics([100, 200], [110, 180])
    assert result["MAE"] == pytest.approx(15)
    assert result["RMSE"] == pytest.approx(np.sqrt(250))
    assert result["MAPE"] == pytest.approx(10)


def test_backtest_never_shows_future_values_to_a_method():
    series = pd.Series(np.arange(20.0), index=range(2000, 2020))
    seen = []

    def spy(history, horizon):
        seen.append(history[-1])
        return np.zeros(horizon)

    result = fc.backtest(series, [2010, 2014], horizon=5, methods={"spy": spy})
    assert seen == [10, 14]
    assert result["year"].tolist() == [*range(2011, 2016), *range(2015, 2020)]
