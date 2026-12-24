"""Write the tables that the Power BI dashboard reads.

Run from the repository root, after `python src/oil_data.py`:

    python src/export_powerbi.py

The tables form a "star schema": `country` and `year` describe things, and the
other tables hold the numbers and link to them.
"""

import pandas as pd

import forecasting as fc
import oil_data
import prices
import segmentation

OUT_DIR = oil_data.ROOT / "data" / "powerbi"


def forecast_tables(countries):
    """One table with history and outlook, one with the test scores."""
    production = countries.pivot(index="year", columns="country", values="oil_production_kbd") / 1000
    lines, scores = [], []
    for country in fc.PRODUCERS:
        history = production[country].dropna()
        method, score, outlook = fc.run_country(history)
        # The last actual year is also the first point of the outlook, so the
        # two lines meet in the chart.
        start = pd.DataFrame({"forecast": history.iloc[-1:], "low": history.iloc[-1:], "high": history.iloc[-1:]})
        table = pd.concat([start, outlook]).join(history.rename("actual"), how="outer")
        lines.append(table.rename_axis("year").reset_index().assign(country=country))
        score = score.reset_index()
        score["chosen"] = (score["method"] == method).map({True: "yes", False: "no"})
        scores.append(score.assign(country=country))
    line_columns = ["country", "year", "actual", "forecast", "low", "high"]
    score_columns = ["country", "stage", "method", "MAE", "RMSE", "MAPE", "chosen"]
    return pd.concat(lines)[line_columns], pd.concat(scores)[score_columns]


def build_tables(countries, brent):
    info = ["country", "row_type", "region", "opec", "oecd", "eu", "cis"]
    outlook, scores = forecast_tables(countries)
    last_year = outlook["year"].max()
    group_columns = ["country", "group", *segmentation.FEATURES]
    return {
        "country": countries[info].drop_duplicates(),
        "year": pd.DataFrame({"year": range(countries["year"].min(), last_year + 1)}),
        "energy": countries[["country", "year", *oil_data.MEASURES]],
        "price": brent.reset_index(),
        "forecast": outlook,
        "forecast_score": scores,
        "producer_group": segmentation.add_groups(segmentation.producer_facts(countries)).reset_index()[group_columns],
    }


if __name__ == "__main__":
    countries, _ = oil_data.build()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, table in build_tables(countries, prices.load_brent()).items():
        table.to_csv(OUT_DIR / f"{name}.csv", index=False)
        print(f"{name}.csv: {len(table):,} rows")
