"""Build the analysis database from a copy of the AI Job Hunter database.

Usage:  python src/prepare_data.py [path/to/jobs.db]
        (default: data/jobs_source.db, a copy you make yourself, see README)
Writes: data/job_market.db with two tables:
        postings(job_id, title, location, source, date_found, has_description,
                 title_family, seniority, region)
        job_skills(job_id, skill, skill_list)

Only non-personal fields are kept: no company names, URLs, raw API data or the
personal AI analysis from the job hunter. Duplicate postings (same title, company
and location, common in repeated alert emails) are counted once.
"""

import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify import BASE_SKILLS, extract_skills, region, seniority, title_family  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = ROOT / "data" / "jobs_source.db"
OUT_PATH = ROOT / "data" / "job_market.db"


def load_source(path):
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as conn:
        return pd.read_sql_query(
            "SELECT id, title, company, location, source, date_found, description FROM jobs", conn)


def deduplicate(df):
    key = (df["title"].fillna("").str.strip().str.lower() + "|"
           + df["company"].fillna("").str.strip().str.lower() + "|"
           + df["location"].fillna("").str.strip().str.lower())
    return df.loc[~key.duplicated()].copy()


def build(df):
    postings = pd.DataFrame({
        "job_id": df["id"],
        "title": df["title"].str.strip(),
        "location": df["location"].str.strip(),
        "source": df["source"],
        "date_found": df["date_found"].str[:10],
        "has_description": df["description"].fillna("").str.strip().ne("").astype(int),
        "title_family": df["title"].map(title_family),
        "seniority": df["title"].map(seniority),
        "region": df["location"].map(region),
    })
    rows = []
    for job_id, text in zip(df["id"], df["description"]):
        if isinstance(text, str) and text.strip():
            for skill in extract_skills(text):
                rows.append((job_id, skill, "base" if skill in BASE_SKILLS else "extra"))
    skills = pd.DataFrame(rows, columns=["job_id", "skill", "skill_list"])
    return postings, skills


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    if not source.exists():
        raise SystemExit(f"{source} not found: copy jobs.db first (see README)")
    raw = load_source(source)
    unique = deduplicate(raw)
    postings, skills = build(unique)

    OUT_PATH.unlink(missing_ok=True)
    with sqlite3.connect(OUT_PATH) as conn:
        postings.to_sql("postings", conn, index=False)
        skills.to_sql("job_skills", conn, index=False)
        conn.execute("CREATE INDEX idx_skills_job ON job_skills(job_id)")
        conn.execute("CREATE INDEX idx_postings_job ON postings(job_id)")

    print(f"source rows: {len(raw):,}")
    print(f"duplicates removed: {len(raw) - len(unique):,}")
    print(f"unique postings: {len(postings):,} "
          f"({postings['has_description'].sum():,} with a description)")
    print(f"skill mentions: {len(skills):,}")
    print(f"saved {OUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
