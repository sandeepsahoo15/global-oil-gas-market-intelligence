"""Load, clean and validate the Energy Institute (EI) oil and gas data.

Run from the repository root to rebuild the clean tables:

    python src/oil_data.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "EI_Statistical_Review_2026_narrow.csv"
PROCESSED_DIR = ROOT / "data" / "processed"

# The raw file has 90 variables. These are the ones this project uses.
VARIABLES = {
    "oilprod_kbd": "oil_production_kbd",
    "oilcons_kbd": "oil_consumption_kbd",
    "gasprod_bcm": "gas_production_bcm",
    "gascons_bcm": "gas_consumption_bcm",
}
MEASURES = list(VARIABLES.values())

# EI publishes "Other Africa" AND its pieces ("Other Eastern Africa", ...).
# Keeping both would count the same barrels twice, so the pieces are dropped.
SUBREGION_PIECES = [
    "Other Eastern Africa",
    "Other Middle Africa",
    "Other Northern Africa",
    "Other Southern Africa",
    "Other Western Africa",
    "Other Caribbean",
    "Other South America",
]

FLAGS = ["OPEC", "OECD", "EU", "CIS"]


def load_raw(path=RAW_FILE):
    """Read the raw EI file."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. data/README.md explains how to get it.")
    return pd.read_csv(path)


def classify(name):
    """Say what kind of row a name is, so totals never mix with countries."""
    if name.startswith("Total "):
        return "total"
    if name in SUBREGION_PIECES:
        return "subregion_piece"
    if name.startswith("Other "):
        return "other"
    if name == "USSR":
        return "historical"
    return "country"


def to_wide(raw):
    """Turn one row per measurement into one row per country and year."""
    selected = raw[raw["Var"].isin(VARIABLES)]
    wide = selected.pivot(index=["Country", "Year"], columns="Var", values="Value")
    wide = wide.rename(columns=VARIABLES).reindex(columns=MEASURES).reset_index()
    wide.columns.name = None
    wide = wide.rename(columns={"Country": "country", "Year": "year"})
    wide["row_type"] = wide["country"].map(classify)
    return wide


def clean(raw):
    """Return two tables: country-level rows, and published totals.

    The country table keeps "Other ..." and USSR rows, because without them
    the rows would not add up to the world total.
    """
    wide = to_wide(raw)
    totals = wide[wide["row_type"] == "total"].drop(columns="row_type")

    info = raw.drop_duplicates("Country").set_index("Country")
    countries = wide[wide["row_type"].isin(["country", "other", "historical"])].copy()
    # "Other Africa" has no region in the raw file, but its name tells us.
    region_from_name = countries["country"].str.removeprefix("Other ")
    countries["region"] = countries["country"].map(info["Region"]).fillna(region_from_name)
    for flag in FLAGS:
        countries[flag.lower()] = countries["country"].map(info[flag]).fillna(0).astype(int)

    order = ["country", "year", "row_type", "region", *[f.lower() for f in FLAGS], *MEASURES]
    countries = countries[order].sort_values(["country", "year"]).reset_index(drop=True)
    totals = totals.sort_values(["country", "year"]).reset_index(drop=True)
    return countries, totals


def largest_gap(countries, totals, measure, total_name="Total World"):
    """Largest yearly gap between summed rows and a published total, in percent."""
    published = totals[totals["country"] == total_name].set_index("year")[measure].dropna()
    summed = countries.groupby("year")[measure].sum().reindex(published.index)
    return float(((summed - published).abs() / published).max() * 100)


def validate(countries, totals, tolerance_pct=0.01):
    """Stop with an error if the clean data breaks a basic rule."""
    if countries.duplicated(["country", "year"]).any():
        raise ValueError("Duplicate country-year rows")
    if (countries[MEASURES] < 0).any().any():
        raise ValueError("Negative production or consumption")
    for measure in MEASURES:
        checks = {"Total World": countries}
        for region, rows in countries.groupby("region"):
            checks[f"Total {region}"] = rows
        for total_name, rows in checks.items():
            gap = largest_gap(rows, totals, measure, total_name)
            if gap > tolerance_pct:
                raise ValueError(f"{measure}: rows differ from {total_name} by {gap:.2f}%")


def find_year_gaps(countries, measure):
    """List missing years between a country's first and last reported year."""
    gaps = {}
    reported = countries.dropna(subset=[measure])
    for country, rows in reported.groupby("country"):
        years = set(rows["year"])
        missing = sorted(set(range(min(years), max(years) + 1)) - years)
        if missing:
            gaps[country] = missing
    return gaps


def build(raw_path=RAW_FILE, out_dir=PROCESSED_DIR):
    """Clean, validate and save both tables."""
    countries, totals = clean(load_raw(raw_path))
    validate(countries, totals)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    countries.to_csv(out_dir / "oil_gas_countries.csv", index=False)
    totals.to_csv(out_dir / "oil_gas_totals.csv", index=False)
    return countries, totals


if __name__ == "__main__":
    countries, totals = build()
    print(f"Saved {len(countries):,} country rows and {len(totals):,} total rows to {PROCESSED_DIR}")
