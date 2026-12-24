"""Brent oil prices, and how they moved together with world oil volumes."""

import pandas as pd

from oil_data import ROOT

PRICE_FILE = ROOT / "data" / "external" / "brent_annual_eia.csv"
# EIA's Brent series starts in May 1987, so 1987 is not a full year and the
# first fair year-on-year change is 1989 against 1988.
FIRST_FULL_YEAR = 1988


def load_brent(path=PRICE_FILE):
    """Average Brent price per year, US dollars a barrel, not adjusted for inflation."""
    return pd.read_csv(path, index_col="year")["brent_usd_per_barrel"]


def yearly_changes(table):
    """Change from the year before, in percent, for full price years only."""
    return table.loc[FIRST_FULL_YEAR:].pct_change(fill_method=None).dropna() * 100
