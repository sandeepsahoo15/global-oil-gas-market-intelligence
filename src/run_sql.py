"""Run every query in `sql/` and save each result as a CSV file.

Run from the repository root, after the MySQL steps in sql/README.md:

    python src/run_sql.py

The connection uses these environment variables, with defaults for a local
install: MYSQL_HOST, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB.
"""
import os
import re

import pandas as pd

from oil_data import ROOT

OUT_DIR = ROOT / "outputs" / "sql"


def read_queries(sql_dir=ROOT / "sql"):
    """Return {name: query} for every block that starts with `-- @name:`."""
    queries = {}
    for path in sorted(sql_dir.glob("0[3-9]_*.sql")):
        for block in re.split(r"^-- @name: ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
            name, body = block.split("\n", 1)
            queries[name.strip()] = body[:body.rindex(";")].strip()
    return queries


def main():
    import pymysql

    connection = pymysql.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DB", "oil_market"),
    )
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with connection, connection.cursor() as cursor:
        for name, query in read_queries().items():
            cursor.execute(query)
            result = pd.DataFrame(cursor.fetchall(), columns=[column[0] for column in cursor.description])
            result.to_csv(OUT_DIR / f"{name}.csv", index=False)
            print(f"{name}: {len(result)} rows")


if __name__ == "__main__":
    main()
