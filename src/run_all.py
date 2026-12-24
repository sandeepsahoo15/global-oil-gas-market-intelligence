"""Rebuild the whole project with one command.

Run from the repository root:

    python src/run_all.py

The MySQL step is skipped with a message if MySQL cannot be reached. Nothing
else depends on it. Set MYSQL_USER and MYSQL_PASSWORD if your login needs them.
"""
import os
import subprocess
import sys

from oil_data import ROOT

STEPS_BEFORE_SQL = ["oil_data.py"]
STEPS_AFTER_SQL = ["segmentation.py", "overview.py", "build_excel.py", "export_powerbi.py"]


def run_step(name):
    print(f"\n> {name}", flush=True)
    subprocess.run([sys.executable, ROOT / "src" / name], check=True, cwd=ROOT)


def run_mysql():
    """Create the database, load it, and save the query results."""
    command = ["mysql", "--local-infile=1", "-h", os.getenv("MYSQL_HOST", "localhost"), "-u", os.getenv("MYSQL_USER", "root")]
    # MYSQL_PWD keeps the password out of the command, where others could see it.
    env = {**os.environ, "MYSQL_PWD": os.getenv("MYSQL_PASSWORD", "")}
    for name in ["01_schema.sql", "02_load_data.sql"]:
        print(f"\n> {name}", flush=True)
        with open(ROOT / "sql" / name, encoding="utf-8") as file:
            subprocess.run(command, stdin=file, check=True, cwd=ROOT, env=env)
    run_step("run_sql.py")


def main():
    for step in STEPS_BEFORE_SQL:
        run_step(step)
    try:
        run_mysql()
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        print(f"MySQL step skipped: {error}")
    for step in STEPS_AFTER_SQL:
        run_step(step)
    print("\nDone. The notebooks are not part of this command: run them in Jupyter.")


if __name__ == "__main__":
    main()
