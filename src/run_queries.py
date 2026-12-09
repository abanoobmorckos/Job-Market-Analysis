"""Run every sql/*.sql file against data/job_market.db and save each result to reports/<name>.csv.

Usage:  python src/run_queries.py
"""

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "job_market.db"
SQL_DIR = ROOT / "sql"
REPORTS = ROOT / "reports"


def main():
    if not DB_PATH.exists():
        raise SystemExit("data/job_market.db not found: run python src/prepare_data.py first")

    REPORTS.mkdir(exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        for sql_file in sorted(SQL_DIR.glob("*.sql")):
            result = pd.read_sql_query(sql_file.read_text(), conn)
            out = REPORTS / f"{sql_file.stem}.csv"
            result.to_csv(out, index=False)
            print(f"{sql_file.name:28s} -> {out.relative_to(ROOT)} ({len(result)} rows)")


if __name__ == "__main__":
    main()
