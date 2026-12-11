# Global Oil & Gas Market Intelligence & Production Forecasting

> **Status: 🚧 In progress.** This repository is under active development.

## Objective

Analyse global oil and gas production, consumption, trade and price trends across countries and regions, identify major market shifts, and forecast the future supply outlook of the major oil-producing regions. The results will be presented in an interactive Power BI dashboard.

## Data source

- **[Energy Institute – Statistical Review of World Energy](https://www.energyinst.org/statistical-review)**: country-level oil and gas production, consumption, trade and prices from 1965 onward (free Excel/CSV download).
- **[Our World in Data – Energy](https://ourworldindata.org/energy)**: supplementary country-level energy data.

## Tools

- **Python:** pandas, NumPy, Matplotlib, statsmodels
- **Power BI:** Power Query, DAX, interactive dashboard
- **Excel:** initial data inspection

## Roadmap

- [ ] **Data collection and cleaning:** load the raw data, handle missing values, standardise country and region names, and reshape it into tidy time series.
- [ ] **Exploratory analysis:** production and consumption trends, top producers, market share, and supply versus demand by region.
- [ ] **Forecasting:** a linear-trend baseline, then ARIMA/Prophet models, compared using MAE and RMSE, with years where actual values deviated from the forecast flagged.
- [ ] **Power BI dashboard:** country-wise production, market share, supply–demand trends, and forecast versus actual, with slicers by country, region and year.

## Planned repository structure

```
├── data/
│   ├── raw/          # original downloaded files
│   └── processed/    # cleaned datasets
├── notebooks/        # exploration and forecasting notebooks
├── dashboard/        # Power BI file and screenshots
└── README.md
```

## License

This project is licensed under the [MIT License](LICENSE).
