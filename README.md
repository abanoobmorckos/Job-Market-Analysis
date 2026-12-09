# Job Market Analysis (SQL + Python)

What do the jobs I am applying for actually ask for, and where are they? This project analyzes the 1,000 postings collected by my own job-search pipeline, [AI Job Hunter](https://github.com/abanoobmorckos/AI-Job-Hunter), to see which roles, regions and skills show up, and what that means for my next steps.

**It is a sample, not the whole market.** The postings come from two remote-job boards (Jobicy, Remotive) searched with my target keywords and from LinkedIn job-alert emails for my target roles and cities, collected between 17 October and 9 December 2026.

## Key results

| | |
| --- | --- |
| Unique postings (79 duplicates removed) | 921 |
| Postings with a full description (used for skills) | 386 |
| Data, AI and automation roles | 212 (23.0%) |
| Region with most postings | Europe / EMEA, 323 (35.1%) |
| Egypt | 244 postings, 80 of them data / AI / automation |
| UAE / Gulf | 0 |
| Titles saying Senior / Lead | 295 (32.0%) |
| Titles saying Junior / Entry | 21 (2.3%) |

**Top 10 skills** in the 386 described postings:

| Skill | Postings | % |
| --- | --- | --- |
| Python | 137 | 35.5% |
| Kubernetes | 93 | 24.1% |
| TypeScript | 76 | 19.7% |
| PostgreSQL | 67 | 17.4% |
| AWS | 62 | 16.1% |
| SQL | 60 | 15.5% |
| LLMs / Generative AI | 53 | 13.7% |
| Machine Learning | 49 | 12.7% |
| Docker | 45 | 11.7% |
| JavaScript | 43 | 11.1% |

In the 45 described Data Science / ML / AI postings, 66.7% mention Python and 64.4% mention LLMs or generative AI.

Full write-up with charts, conclusions and limits: [reports/findings.md](reports/findings.md).

![Top skills](reports/figures/03_top_skills.png)

## How it works

1. **`src/prepare_data.py`** reads a copy of the AI Job Hunter database (read-only), keeps only non-personal fields (title, location, source, date, description), removes duplicate postings and classifies each one:
   - **title family** (Data Analyst / BI, Data Science / ML / AI, Data Engineering, Python Developer, Automation, Software, non-tech),
   - **seniority** stated in the title,
   - **region** of the location (Egypt, Cyprus, UAE / Gulf, Europe / EMEA, North America, worldwide, multi-region),
   - **skills** mentioned in the description: the skill list from AI Job Hunter's matcher plus 15 common tools (cloud, containers, BI tools, LLMs).
2. **`sql/`** answers the questions in SQL, and **`src/run_queries.py`** saves each result to `reports/*.csv`.
3. **`analysis/charts.py`** draws the charts and computes the key numbers.

All rules live in `src/classify.py`. They match whole words only, so "ai" does not match inside "maintain" and "ml" does not match inside "html".

## SQL concepts used

- `GROUP BY` with conditional aggregation (`SUM(CASE WHEN ...)`) to pivot title families per region
- Skill flags per posting with `MAX(CASE WHEN ...)`, then the share per family with `AVG`
- Window functions: `SUM(COUNT(*)) OVER ()` for shares of total, `RANK()` for the skill ranking
- CTEs, `LEFT JOIN`, `HAVING`, `UNION ALL` for a total row

## Project structure

```
├── src/
│   ├── classify.py         # title family, seniority, region and skill rules
│   ├── prepare_data.py     # copy of jobs.db -> data/job_market.db (non-personal fields only)
│   └── run_queries.py      # runs sql/*.sql -> reports/*.csv
├── sql/                    # one file per question, each with a comment
├── analysis/
│   └── charts.py           # charts and key numbers
├── tests/
│   └── test_classify.py    # pytest tests for the rules
├── reports/                # results, charts and findings.md
├── data/                   # not committed
└── requirements.txt
```

## How to run

The input is the `jobs.db` file created by AI Job Hunter. It is not in this repository. Copy it yourself:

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

## Limitations

- **Sample bias:** the sources and keywords were chosen for my own search, so the mix of roles and regions reflects my alerts, not the market.
- **Skills come from 386 of 921 postings**, all from remote boards. LinkedIn alert emails have no description, and none of the 23 Data Analyst / BI postings has one, so the sample says nothing about skills for analyst roles.
- **Keyword rules:** a title like "iOS Developer - AI Finance Agent" counts as an AI role because it mentions AI, and "Excel" can match the verb "excel".
- **Short window:** about 7 weeks, and the LinkedIn alerts were imported on one day, so trends over time cannot be measured.
- Remote-board locations are the regions a remote worker may live in, while LinkedIn locations are office cities; the region chart mixes both.
