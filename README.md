# Job Market Analysis (SQL + Python)

Which data and AI jobs are open to someone living in **Egypt**, the **UAE** or **Cyprus**, what do
they ask for, and how many are junior-friendly? This project analyzes the 1,334 postings
collected by my own job-search pipeline, [AI Job Hunter](https://github.com/abanoobmorckos/AI-Job-Hunter),
with SQL and Python, and reports every result with its sample size and a confidence note.

**It is a sample, not the whole market.** Postings come from public job-board APIs (Himalayas,
Jobicy, Remotive) searched for my target roles and countries, and from LinkedIn job-alert emails,
collected between 17 October and 9 December 2026.

## Key results

| | |
| --- | --- |
| Unique postings (87 duplicates removed) | 1,247 |
| With a full description (used for skills) | 715 |
| Data / AI roles | 473 (37.9%) |
| Data / AI postings open to Egypt / Cyprus / UAE | 266 / 263 / 147 |
| Data / AI postings mentioning Python / SQL | 55.4% / 28.7% (n = 327) |
| ... mentioning LLMs, GenAI, agents or RAG | 40.4% (CI 35.2–45.8%) |
| SQL postings that also ask for Python | 81.1% (77 of 94) |
| Entry level among Egypt data / AI postings with a known level | 8.8% (16 of 182) |
| Postings that publish a salary | 5.1% (64 of 1,247), too few to report levels |
| Title classifier, manual check on a random 50 | 90% correct family, 95% data-role precision |

**Data Analyst postings** (n = 26, indicative only): SQL 73%, Data Visualization 50%, Python 50%,
Excel 35%, Looker 35%, Power BI 23%, Tableau 23%.

Full write-up with charts, confidence intervals, limits and *what this means for a junior data
analyst applying from Egypt*: [reports/findings.md](reports/findings.md).

![Markets](reports/figures/01_markets.png)
![Top skills](reports/figures/02_top_skills.png)

## How it works

1. **`src/prepare_data.py`** reads a copy of the AI Job Hunter database (read-only) and keeps only
   non-personal fields (title, location, source, date, description, level field, salary). It
   removes duplicates (same normalized title, company and location) and classifies each posting:
   - **title family**: Data Analyst, BI / Reporting, Data Scientist, Data Engineer,
     ML / AI Engineer, AI & Automation, AI Data Annotation, Python Developer, software, non-tech;
   - **level**: from the title, else the board's own level field, else "N years of experience"
     found in the description;
   - **region** of the location, and the **target markets** (EG, AE, CY) the posting is open to;
   - **skills**: 48 skills in 8 groups (SQL, Python, Excel, Power BI, DAX, Tableau, Looker, dbt,
     Airflow, Spark, Pandas, scikit-learn, LLMs, RAG, LangChain, Ollama, n8n, Make, Zapier, cloud...);
   - **salary** where the board gives a structured one.
2. **`sql/`** answers 12 questions in SQL, and **`src/run_queries.py`** saves each result to
   `reports/*.csv`.
3. **`analysis/charts.py`** draws the charts, computes the key results with 95% Wilson confidence
   intervals (`reports/key_results.csv`, results under n = 30 flagged) and scores the manual spot
   checks in `checks/` (`reports/spot_check.csv`).

All rules live in `src/classify.py` and `src/regions.py`. They match whole words only, so "ai"
does not match inside "maintain" and "ml" does not match inside "html".

## Checking the classifier

Two random samples of 50 titles were labelled by hand (`checks/spot_check_round*.csv`). Round 1
scored 92% correct families; its errors became rules and tests. A fresh round 2 scored 90%
correct families, 95.0% precision and 90.5% recall for "is a data / AI role".

## SQL concepts used

- CTEs and `JOIN`s across three tables (`postings`, `job_skills`, `posting_markets`)
- Window functions: `ROW_NUMBER() OVER (PARTITION BY ...)` for top-N per group, `RANK()`,
  `SUM(COUNT(*)) OVER ()` for shares of total
- Self-join for skill co-occurrence (which skills appear with Python and SQL)
- Conditional aggregation (`SUM(CASE WHEN ...)`), `NULLIF` for safe division, `UNION ALL`

## Project structure

```
├── src/
│   ├── classify.py         # title family, level, markets and skill rules
│   ├── regions.py          # location -> region
│   ├── prepare_data.py     # copy of jobs.db -> data/job_market.db (non-personal fields only)
│   └── run_queries.py      # runs sql/*.sql -> reports/*.csv
├── sql/                    # one file per question, each with a comment
├── analysis/
│   └── charts.py           # charts, confidence intervals, spot-check scores
├── checks/                 # hand-labelled spot-check samples
├── tests/
│   └── test_classify.py    # pytest tests for the rules
├── reports/                # results, charts and findings.md
├── data/                   # not committed
└── requirements.txt
```

## How to run

The input is the `jobs.db` file created by AI Job Hunter. It is not in this repository. Copy it
yourself (a read-only copy is enough):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

mkdir -p data
cp ../AI-Job-Hunter/jobs.db data/jobs_source.db

python src/prepare_data.py        # or: python src/prepare_data.py path/to/jobs.db
python src/run_queries.py
python analysis/charts.py
pytest -q
```

## Data sources

Job data comes from the public APIs of [Himalayas](https://himalayas.app),
[Jobicy](https://jobicy.com) and [Remotive](https://remotive.com), used within their terms, and
from LinkedIn job-alert emails sent to my own inbox. No company names, links or personal data
are stored in this repository.

## Limitations

- **Sample bias:** sources and keywords were chosen for my own search, so the mix of roles and
  markets reflects my alerts and the boards' coverage, not the whole market.
- **Skills come from 715 of 1,247 postings**, all from remote boards: LinkedIn alerts have no
  description, so on-site Egyptian jobs are missing from the skill results.
- **Small groups:** Data Analyst, Data Scientist and BI / Reporting have fewer than 30 described
  postings; their results are indicative only.
- **No on-site UAE jobs:** the UAE results are remote jobs open to UAE residents, plus 17 located
  in the UAE.
- **Keyword rules** are about 90% accurate on titles; skill matches can include false positives
  such as the verb "excel".
- **Short window** (about 7 weeks), so no trends over time.
