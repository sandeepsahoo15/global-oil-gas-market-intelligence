Global Oil & Gas Market Intelligence & Production Forecasting
An independent market-analytics project studying how the global oil market has evolved since 1965: who produces and consumes oil, how supply has shifted between regions, how important OPEC is, and what a reasonable production outlook looks like.

Status: In progress (started October 2026)

Objective
Use official energy data to answer genuine market-research questions, then communicate the results through SQL analysis, Python analysis, a forecasting model and an interactive Power BI dashboard.

Research questions
How has global oil production evolved from 1965 to 2025?
Which countries have driven growth in global production?
How has the geographical distribution of production changed?
How has consumption evolved relative to production?
How has OPEC's share of global production changed?
Which countries show sustained production growth or decline?
How are production, consumption and prices related (correlation, not causation)?
Can historical data support a reasonable production outlook for major producers?
Data source
Energy Institute, Statistical Review of World Energy 2026, consolidated dataset, narrow-format CSV.
Coverage: annual data, 1965-2025, country and region level.
Core variables: oilprod_kbd (oil production, thousand barrels/day), oilcons_kbd (oil consumption, thousand barrels/day), plus Region, SubRegion and OPEC/OECD/EU/CIS flags.
A data_dictionary documenting source, units, coverage and limitations will be added to data/.
Planned workflow
Step	Description	Status
1	Data exploration and validation (Python)	In progress
2	Clean oil market dataset (data/processed/)	Planned
3	Market analysis: top producers, growth, market share, supply-demand ratio	Planned
4	SQL database and analytical queries	Planned
5	Forecasting with train/test validation (MAE, RMSE, MAPE)	Planned
6	Power BI dashboard	Planned
7	Written market insights and limitations	Planned
Methods
Market share = country production / global production x 100
Growth rate = (production this year - production last year) / production last year x 100
Supply-demand ratio = production / consumption
Forecasts are evaluated on held-out years, and results (including poor ones) are reported honestly.
Planned repository structure
data/raw, data/processed
notebooks/   exploration, market analysis, forecasting
sql/         schema and analytical queries
src/         reusable Python modules
dashboard/   Power BI file
reports/     market insights
images/      dashboard previews
Tech stack
Python (pandas, NumPy, Matplotlib, scikit-learn), SQL (MySQL), Power BI (Power Query, DAX), Excel, Git/GitHub.

Limitations
Production and consumption figures are not trade flows, so exporter/importer status will use actual trade data where used. Correlations in this project are not claimed as causal. Findings will be added once the analysis is complete.

## License

This project is licensed under the [MIT License](LICENSE).
