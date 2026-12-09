"""Build the analysis database from a copy of the AI Job Hunter database.

Usage:  python src/prepare_data.py [path/to/jobs.db]
        (default: data/jobs_source.db, a copy you make yourself, see README)
Writes: data/job_market.db with these tables:
        postings        one row per unique posting (non-personal fields only)
        job_skills      (job_id, skill, skill_group) for postings with a description
        posting_markets (job_id, market) for the target markets EG, AE, CY

Only non-personal fields are kept: no company names, URLs, raw API data or the
personal AI analysis from the job hunter. Duplicates (same normalized title, company
and location, common in repeated alert emails and in boards that list a job twice)
are counted once.
"""

import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify import (  # noqa: E402
    DATA_FAMILIES, SKILL_GROUP, extract_skills, level, markets, normalize, title_family,
    years_required,
)
from regions import normalize_region  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = ROOT / "data" / "jobs_source.db"
OUT_PATH = ROOT / "data" / "job_market.db"

_SALARY = re.compile(r"^([A-Z]{3})\s+(\d+)?-(\d+)?\s+per\s+(\w+)")


def load_source(path):
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as conn:
        columns = {row[1] for row in conn.execute("PRAGMA table_info(jobs)")}
        optional = [c for c in ("experience", "search_country", "salary") if c in columns]
        query = ("SELECT id, title, company, location, source, date_found, description"
                 + "".join(f", {c}" for c in optional) + " FROM jobs")
        df = pd.read_sql_query(query, conn)
    for column in ("experience", "search_country", "salary"):
        if column not in df:
            df[column] = None
    return df


def dedup_key(df):
    return (df["title"].map(normalize) + "|" + df["company"].map(normalize) + "|"
            + df["location"].map(normalize))


def deduplicate(df):
    """Keep the first row of each normalized (title, company, location); prefer rows with a description."""
    df = df.assign(_has_desc=df["description"].fillna("").str.strip().ne(""))
    df = df.sort_values(["_has_desc", "id"], ascending=[False, True])
    df = df.loc[~dedup_key(df).duplicated()].sort_values("id")
    return df.drop(columns="_has_desc")


def parse_salary(text):
    """Structured salary from Himalayas ('USD 40000-60000 per annual') -> (currency, min, max, period).
    Free-text salaries from other sources return None."""
    match = _SALARY.match(text if isinstance(text, str) else "")
    if not match:
        return None
    currency, low, high, period = match.groups()
    low = float(low) if low else None
    high = float(high) if high else None
    if low is None and high is None:
        return None
    return currency, low or high, high or low, period


def build(df):
    rows, skills, market_rows = [], [], []
    for job in df.itertuples(index=False):
        has_desc = isinstance(job.description, str) and job.description.strip() != ""
        region = normalize_region(job.location)
        years = years_required(job.description) if has_desc else None
        found_level, level_from = level(job.title, job.experience, years)
        family = title_family(job.title)
        salary = parse_salary(job.salary)
        rows.append({
            "job_id": job.id,
            "title": (job.title or "").strip(),
            "location": (job.location or "").strip(),
            "source": job.source,
            "date_found": (job.date_found or "")[:10],
            "has_description": int(has_desc),
            "title_family": family,
            "is_data_role": int(family in DATA_FAMILIES),
            "region": region,
            "level": found_level,
            "level_from": level_from,
            "years_required": years,
            "has_salary_text": int(isinstance(job.salary, str) and job.salary.strip() != ""),
            "salary_currency": salary[0] if salary else None,
            "salary_min": salary[1] if salary else None,
            "salary_max": salary[2] if salary else None,
            "salary_period": salary[3] if salary else None,
        })
        if has_desc:
            for skill in extract_skills(job.description):
                skills.append((job.id, skill, SKILL_GROUP[skill]))
        for market in markets(region, job.location, job.search_country, job.source):
            market_rows.append((job.id, market))
    return (pd.DataFrame(rows),
            pd.DataFrame(skills, columns=["job_id", "skill", "skill_group"]),
            pd.DataFrame(market_rows, columns=["job_id", "market"]))


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    if not source.exists():
        raise SystemExit(f"{source} not found: copy jobs.db first (see README)")
    raw = load_source(source)
    unique = deduplicate(raw)
    postings, skills, market_rows = build(unique)

    OUT_PATH.unlink(missing_ok=True)
    with sqlite3.connect(OUT_PATH) as conn:
        postings.to_sql("postings", conn, index=False)
        skills.to_sql("job_skills", conn, index=False)
        market_rows.to_sql("posting_markets", conn, index=False)
        conn.execute("CREATE INDEX idx_skills_job ON job_skills(job_id)")
        conn.execute("CREATE INDEX idx_markets_job ON posting_markets(job_id)")
        conn.execute("CREATE INDEX idx_postings_job ON postings(job_id)")

    print(f"source rows: {len(raw):,}")
    print(f"duplicates removed: {len(raw) - len(unique):,}")
    print(f"unique postings: {len(postings):,} "
          f"({postings['has_description'].sum():,} with a description)")
    print(f"data / AI postings: {postings['is_data_role'].sum():,}")
    print(f"skill mentions: {len(skills):,}, market links: {len(market_rows):,}")
    print(f"saved {OUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
