# Data

The oil and gas volumes are **not stored in this repository**. They belong to the Energy Institute (EI), and I found no licence that clearly allows republishing them here.

## Get the data

1. Open the [Statistical Review of World Energy](https://www.energyinst.org/statistical-review) and download the 2026 **consolidated dataset, narrow format** (CSV).
2. Save it as `data/raw/EI_Statistical_Review_2026_narrow.csv`.
3. From the repository root, run `python src/oil_data.py`.

This creates two files in `data/processed/`.

## Data dictionary

### `oil_gas_countries.csv`: one row per country and year

| Column | Meaning |
|---|---|
| `country` | Name used by EI |
| `year` | 1965 to 2025 |
| `row_type` | `country`, `other` (small producers grouped by EI) or `historical` (USSR, before 1985) |
| `region` | EI region. For `other` rows it is taken from the name |
| `opec`, `oecd`, `eu`, `cis` | 1 = member, 0 = not. One fixed list for all years, as supplied by EI |
| `oil_production_kbd` | Crude oil, condensate and natural gas liquids, thousand barrels a day (EI: `oilprod_kbd`) |
| `oil_consumption_kbd` | Oil consumption, thousand barrels a day (EI: `oilcons_kbd`) |
| `gas_production_bcm` | Natural gas production, billion cubic metres, from 1970 (EI: `gasprod_bcm`) |
| `gas_consumption_bcm` | Natural gas consumption, billion cubic metres (EI: `gascons_bcm`) |

### `oil_gas_totals.csv`: one row per published total and year

`country` holds the name of the total, such as `Total World` or `Total OPEC`. The four measures are the same as above.

### `external/brent_annual_eia.csv`: one row per year (stored here)

| Column | Meaning |
|---|---|
| `year` | 1987 to 2025. The series starts in May 1987, so that year is not complete |
| `brent_usd_per_barrel` | Average Europe Brent spot price, US dollars a barrel, not adjusted for inflation |

Source: [US Energy Information Administration](https://www.eia.gov/dnav/pet/hist/LeafHandler.ashx?n=pet&s=rbrte&f=a), release of 21 October 2026. EIA data is in the [public domain](https://www.eia.gov/about/copyrights_reuse.php).

## Things to know before using it

- **An empty cell is not zero.** It means EI does not list that country separately for that year.
- **Do not mix the two files in one sum.** The totals already contain the countries.
- **Overlapping rows were removed.** EI publishes both `Other Africa` and its pieces, such as `Other Eastern Africa`. Only the first is kept. The same applies to South and Central America.
- **USSR and Russia are separate.** The USSR row covers 1965 to 1984, and Russia starts in 1985.
- **A few years are missing:** Chad oil 2000 to 2002, Libya gas 2010 and 2011, and Norway gas 1998.
- **There is no price or trade data** in the EI file. Prices come from the EIA file above.
