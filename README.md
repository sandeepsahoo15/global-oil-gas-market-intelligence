# Global Oil & Gas Market Intelligence & Production Forecasting

An independent market-analytics project studying how the global oil market has evolved since 1965: who produces and consumes oil, how supply has shifted between regions, how important OPEC is, and what a reasonable production outlook looks like.

**Status: In progress** (started October 2026)

## Key findings so far

![Change in oil production from 2015 to 2025 by country](images/growth_2015_2025.png)

- World oil production reached 100.6 million barrels a day (mb/d) in 2025, up 8.9 mb/d in ten years. The US rise of 8.3 mb/d is almost as large as that net total.
- The US, Saudi Arabia and Russia produce 43% of the world's oil.
- The group of countries EI flags as OPEC produced 50% of the world's oil in 1973 and 34% in 2025. That fixed list includes the UAE, which left OPEC in May 2026.
- The US has produced more oil than it consumes since 2023. China produces a quarter of what it uses.

![Oil production outlook to 2030 for the US, Saudi Arabia and Russia](images/forecast_outlook.png)

- For each country, the forecasting method was chosen on data up to 2020 and then tested on 2021 to 2025. Average errors in the test were 1.7% for the US, 3.6% for Saudi Arabia and 2.6% for Russia. Over 2000 to 2020 the same methods missed by 8% to 12%, so the test period was a kind one.
- The outlook uses data to 2025 only. It does not include the 2026 Middle East supply disruptions, so the Saudi line is a "normal year" scenario, not a prediction.

## Objective

Use official energy data to answer genuine market-research questions, then communicate the results through SQL analysis, Python analysis, a forecasting model and an interactive Power BI dashboard.

## Research questions

1. How has global oil production evolved from 1965 to 2025?
2. Which countries have driven growth in global production?
3. How has the geographical distribution of production changed?
4. How has consumption evolved relative to production?
5. How has OPEC's share of global production changed?
6. Which countries show sustained production growth or decline?
7. How are production, consumption and prices related (correlation, not causation)?
8. Can historical data support a reasonable production outlook for major producers?

## Data source

- **Energy Institute, Statistical Review of World Energy 2026**, consolidated dataset, narrow-format CSV.
- Coverage: annual data, 1965-2025, country and region level.
- Core variables: `oilprod_kbd` (oil production, thousand barrels/day), `oilcons_kbd` (oil consumption, thousand barrels/day), plus Region, SubRegion and OPEC/OECD/EU/CIS flags.
- The data is not stored here. [data/README.md](data/README.md) explains how to get it, and documents units, coverage and limitations.

## Planned workflow

| Step | Description | Status |
|---|---|---|
| 1 | [Data exploration and validation](notebooks/01_clean_and_validate.ipynb) (Python) | Done |
| 2 | Clean oil and gas dataset ([`src/oil_data.py`](src/oil_data.py)) | Done |
| 3 | [Market analysis](notebooks/02_market_analysis.ipynb): top producers, growth, market share, supply-demand ratio | Done, except prices |
| 4 | SQL database and analytical queries | Planned |
| 5 | [Forecasting](notebooks/03_production_forecast.ipynb) with train/test validation (MAE, RMSE, MAPE) | First version done |
| 6 | Power BI dashboard | Planned |
| 7 | Written market insights and limitations | Planned |

## Methods

- **Market share** = country production / global production x 100
- **Growth rate** = (production this year - production last year) / production last year x 100
- **Supply-demand ratio** = production / consumption
- Forecasts are evaluated on held-out years, and results (including poor ones) are reported honestly.

## Run it yourself

```
pip install -r requirements.txt
# download the data first: see data/README.md
python src/oil_data.py     # build the clean tables
python -m pytest           # run the tests
jupyter notebook notebooks/
```

## Repository structure

```
data/        how to get the data, and the data dictionary
notebooks/   cleaning, market analysis, forecasting
src/         reusable Python modules
tests/       checks for the cleaning and forecasting code
images/      charts made by the notebooks
sql/         schema and analytical queries (planned)
dashboard/   Power BI file (planned)
reports/     market insights (planned)
```

## Tech stack

Python (pandas, NumPy, Matplotlib, scikit-learn), SQL (MySQL), Power BI (Power Query, DAX), Excel, Git/GitHub.

## Limitations

The EI file has no price data, so research question 7 needs another source.

Production and consumption figures are not trade flows, so exporter/importer status will use actual trade data where used. Correlations in this project are not claimed as causal.

## License

This project is licensed under the [MIT License](LICENSE). The licence covers the code, not the Energy Institute's data.
