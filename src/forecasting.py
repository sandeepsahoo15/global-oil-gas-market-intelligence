"""Simple production forecasts and a fair way to compare them.

Each method takes past values (oldest first) and a horizon in years, and
returns one forecast per future year.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


def no_change(history, horizon):
    """Baseline: every future year equals the last known year."""
    return np.repeat(float(history[-1]), horizon)


def drift(history, horizon, window=10):
    """Start at the last value and continue the average yearly change."""
    recent = np.asarray(history, dtype=float)[-(window + 1):]
    yearly_change = (recent[-1] - recent[0]) / (len(recent) - 1)
    return np.maximum(recent[-1] + yearly_change * np.arange(1, horizon + 1), 0)


def linear_trend(history, horizon, window=10):
    """Fit a straight line to the last `window` years and extend it."""
    recent = np.asarray(history, dtype=float)[-window:]
    time = np.arange(len(recent)).reshape(-1, 1)
    model = LinearRegression().fit(time, recent)
    future = np.arange(len(recent), len(recent) + horizon).reshape(-1, 1)
    return np.maximum(model.predict(future), 0)


METHODS = {
    "No change": no_change,
    "Drift (10 years)": drift,
    "Linear trend (10 years)": linear_trend,
}


def error_metrics(actual, predicted):
    """MAE and RMSE in the data's units, MAPE in percent."""
    actual, predicted = np.asarray(actual, float), np.asarray(predicted, float)
    error = predicted - actual
    return {
        "MAE": np.abs(error).mean(),
        "RMSE": np.sqrt((error**2).mean()),
        "MAPE": (np.abs(error) / actual).mean() * 100,
    }


def backtest(series, last_train_years, horizon=5, methods=METHODS):
    """Pretend to stand in each past year, forecast, and record the error.

    `series` is indexed by year. Only years up to `last_train_year` are shown
    to a method, so it never sees the answers.
    """
    rows = []
    for last_train_year in last_train_years:
        history = series.loc[:last_train_year]
        future_years = range(last_train_year + 1, last_train_year + horizon + 1)
        actual = series.loc[list(future_years)]
        for name, method in methods.items():
            forecast = method(history.to_numpy(), horizon)
            for step, (year, a, f) in enumerate(zip(future_years, actual, forecast), start=1):
                rows.append((name, last_train_year, step, year, a, f))
    columns = ["method", "last_train_year", "step", "year", "actual", "forecast"]
    return pd.DataFrame(rows, columns=columns)


def score(results):
    """Error metrics per method from a backtest table."""
    scores = {
        name: error_metrics(rows["actual"], rows["forecast"])
        for name, rows in results.groupby("method", sort=False)
    }
    return pd.DataFrame(scores).T


# The settings notebook 3 explains, kept here so that the Excel workbook, the
# Power BI tables and the deck all show the same forecast.
PRODUCERS = ["US", "Saudi Arabia", "Russian Federation"]
HORIZON = 5
SELECTION_YEARS = range(2000, 2016)  # the last target year is 2020
LAST_TRAIN_YEAR = 2020  # 2021 to 2025 is the test


def run_country(series, horizon=HORIZON):
    """Choose a method, test it, then forecast. Returns (method, scores, outlook).

    `series` is one country's production, indexed by year.
    """
    series = series.dropna()
    selection = backtest(series, SELECTION_YEARS, horizon)
    test = backtest(series, [LAST_TRAIN_YEAR], horizon)
    scores = pd.concat({"selection": score(selection), "test": score(test)}, names=["stage", "method"])
    method = scores.loc["selection"]["MAPE"].idxmin()

    past = pd.concat([selection, test])
    past = past[past["method"] == method]
    squared_error = (past["forecast"] - past["actual"]) ** 2
    typical_error = np.sqrt(squared_error.groupby(past["step"]).mean()).to_numpy()
    forecast = METHODS[method](series.to_numpy(), horizon)
    first_year = int(series.index[-1]) + 1
    outlook = pd.DataFrame(
        {"forecast": forecast, "low": np.maximum(forecast - typical_error, 0), "high": forecast + typical_error},
        index=pd.RangeIndex(first_year, first_year + horizon, name="year"),
    )
    return method, scores, outlook
