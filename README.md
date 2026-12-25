# Global Oil & Gas Market Intelligence & Production Forecasting

An independent market-analytics project studying how the global oil market has evolved since 1965: who produces and consumes oil, how supply has shifted between regions, how important OPEC is, and what a reasonable production outlook looks like.

**Status: finished** (October to December 2026)

![Overview of the main results](images/overview.png)

## Key findings

![Change in oil production from 2015 to 2025 by country](images/growth_2015_2025.png)

- World oil production reached 100.6 million barrels a day (mb/d) in 2025, up 8.9 mb/d in ten years. The US rise of 8.3 mb/d is almost as large as that net total.
- The US, Saudi Arabia and Russia produce 43% of the world's oil.
- The group of countries EI flags as OPEC produced 50% of the world's oil in 1973 and 34% in 2025. That fixed list includes the UAE, which left OPEC in May 2026.
- The US has produced more oil than it consumes since 2023. China produces a quarter of what it uses.
- Three groups describe 49 of the 50 producers. Fifteen "growing or steady" countries make 81% of the world's oil. The other 34 have passed their peak, and most are still shrinking.

![Oil producers in three groups](images/producer_groups.png)

![Oil production outlook to 2030 for the US, Saudi Arabia and Russia](images/forecast_outlook.png)

- For each country, the forecasting method was chosen on data up to 2020 and then tested on 2021 to 2025. Average errors in the test were 1.7% for the US, 3.6% for Saudi Arabia and 2.6% for Russia. Over 2000 to 2020 the same methods missed by 8% to 12%, so the test period was a kind one.
- Yearly changes in the Brent price and in world oil production are only loosely linked (correlation 0.31, or 0.11 without the crisis years 2009 and 2020).
- The outlook uses data to 2025 only. It does not include the 2026 Middle East supply disruptions, so the Saudi line is a "normal year" scenario, not a prediction.

The [project report](reports/project_report.pdf) puts the results and six recommendations in an 8-page PDF. [reports/market_insights.md](reports/market_insights.md) adds what each result means for an analyst.

## Dashboard

The Power BI report has six pages. [dashboard/README.md](dashboard/README.md) explains how to open it and how each measure works.

| | |
|---|---|
| ![Overview page](images/powerbi_overview.png) | ![Producers page](images/powerbi_producers.png) |
| ![Producer groups page](images/powerbi_producer_groups.png) | ![Balance and OPEC page](images/powerbi_balance_opec.png) |
| ![Prices page](images/powerbi_prices.png) | ![Forecast page](images/powerbi_forecast.png) |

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
9. Which producers behave alike?

## Data source

- **Energy Institute, Statistical Review of World Energy 2026**, consolidated dataset, narrow-format CSV.
- Coverage: annual data, 1965-2025, country and region level.
- Core variables: `oilprod_kbd` (oil production, thousand barrels/day), `oilcons_kbd` (oil consumption, thousand barrels/day), plus Region, SubRegion and OPEC/OECD/EU/CIS flags.
- **US Energy Information Administration (EIA)**, average Brent price per year, 1987-2025. This is public domain, so it is stored in `data/external/`.
- The Energy Institute data is not stored here. [data/README.md](data/README.md) explains how to get it, and documents units, coverage and limitations.

## Workflow

| Step | Description |
|---|---|
| 1 | [Data exploration and validation](notebooks/01_clean_and_validate.ipynb) (Python) |
| 2 | Clean oil and gas dataset ([`src/oil_data.py`](src/oil_data.py)) |
| 3 | [Market analysis](notebooks/02_market_analysis.ipynb): top producers, growth, market share, supply-demand ratio |
| 4 | [Prices and volumes](notebooks/04_prices.ipynb): Brent price against production and consumption |
| 5 | [SQL database and 22 analytical queries](sql/README.md) (MySQL) |
| 6 | [Forecasting](notebooks/03_production_forecast.ipynb) with train/test validation (MAE, RMSE, MAPE) |
| 7 | [Producer groups](notebooks/05_producer_groups.ipynb) with K-Means ([`src/segmentation.py`](src/segmentation.py)) |
| 8 | Excel workbook ([`src/build_excel.py`](src/build_excel.py)) |
| 9 | [Power BI dashboard](dashboard/README.md) |
| 10 | [Market insights, recommendations and limitations](reports/market_insights.md) |

## Methods

- **Market share** = country production / global production x 100
- **Growth rate** = (production this year - production last year) / production last year x 100
- **Supply-demand ratio** = production / consumption
- **Producer groups** = K-Means on size, ten-year growth and 2025 output as a share of the country's best year. The groups overlap (silhouette score 0.39, where 1 is a clean split), so they describe patterns and are not official categories.
- Forecasts are evaluated on held-out years, and results (including poor ones) are reported honestly.

## Run it yourself

```
pip install -r requirements.txt
# download the data first: see data/README.md
python src/run_all.py      # clean tables, SQL, groups, workbook, Power BI tables
python -m pytest           # run the tests
jupyter notebook notebooks/
```

The SQL step needs MySQL 8. Set `MYSQL_USER` and `MYSQL_PASSWORD` first if your login needs them. Without MySQL, that step is skipped and the rest still runs.

## Repository structure

```
data/        how to get the data, and the data dictionary
notebooks/   cleaning, market analysis, forecasting, prices, producer groups
src/         reusable Python modules
tests/       checks for the Python code
images/      charts and dashboard screenshots
sql/         schema and analytical queries
dashboard/   Power BI project
reports/     project report (PDF), market insights and recommendations
```

## Tech stack

Python (pandas, NumPy, Matplotlib, scikit-learn, openpyxl), SQL (MySQL), Power BI (Power Query, DAX), Excel, Git/GitHub.

## Limitations

Prices are yearly averages and are not adjusted for inflation.

Production and consumption figures are not trade flows, so this project does not say who exports or imports. Correlations in this project are not claimed as causal.

## License

This project is licensed under the [MIT License](LICENSE). The licence covers the code, not the Energy Institute's data.
