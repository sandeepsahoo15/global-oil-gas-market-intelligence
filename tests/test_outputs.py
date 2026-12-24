import pandas as pd
import pytest

import build_excel
import export_powerbi
import oil_data
import prices

needs_data = pytest.mark.skipif(not oil_data.RAW_FILE.exists(), reason="needs the EI file, see data/README.md")


@needs_data
def test_powerbi_tables_link_to_each_other():
    countries, _ = oil_data.clean(oil_data.load_raw())
    tables = export_powerbi.build_tables(countries, prices.load_brent())
    assert tables["country"]["country"].is_unique
    assert tables["year"]["year"].is_unique
    for name in ["energy", "forecast", "forecast_score", "producer_group"]:
        assert set(tables[name]["country"]) <= set(tables["country"]["country"])
    for name in ["energy", "price", "forecast"]:
        assert set(tables[name]["year"]) <= set(tables["year"]["year"])


@needs_data
def test_workbook_has_every_country_row(tmp_path):
    path = build_excel.build(tmp_path / "workbook.xlsx")
    written = pd.read_excel(path, sheet_name="Data countries")
    assert len(written) == len(pd.read_csv(oil_data.PROCESSED_DIR / "oil_gas_countries.csv"))
