# SQL analysis (MySQL 8)

Run these from the repository root, in this order. You need the clean tables first (`python src/oil_data.py`).

```
mysql -u root -p < sql/01_schema.sql
mysql --local-infile=1 -u root -p < sql/02_load_data.sql
mysql -u root -p --table < sql/03_analysis.sql
mysql -u root -p --table < sql/04_market_structure.sql
mysql -u root -p --table < sql/05_demand_gas_prices.sql
```

To save every result as a CSV file in `outputs/sql/`, run `python src/run_sql.py` after the first two lines. `python src/run_all.py` does all of this for you.

On Windows, use Command Prompt for these lines, because PowerShell does not support `<`.

| File | What it does |
|---|---|
| `01_schema.sql` | Creates the `oil_market` database and four tables |
| `02_load_data.sql` | Loads the CSV files, then checks that the countries add up to the world total |
| `03_analysis.sql` | Queries 1 to 7: top producers, growth, OPEC, prices. Then three exercises |
| `04_market_structure.sql` | Queries 8 to 16: how concentrated supply is, records, and who drove growth |
| `05_demand_gas_prices.sql` | Queries 17 to 22: demand, natural gas and price years |

## The tables

- `country`: one row per country, with its region and group flags
- `energy`: one row per country and year, linked to `country`
- `world_totals`: published totals, kept apart so they are never added to the countries
- `brent_price`: average Brent price per year
