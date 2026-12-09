# Findings: what my job-search sample says about data / AI jobs for Egypt, the UAE and Cyprus

Every number here comes from the scripts in this repository (`reports/*.csv`,
`reports/key_results.csv`). Shares come with a 95% Wilson confidence interval where it matters,
and any result based on fewer than 30 postings is marked **indicative only**.

**Read this first: this is a sample, not the whole market.** The postings were collected by my
own job-hunting pipeline ([AI Job Hunter](https://github.com/abanoobmorckos/AI-Job-Hunter))
between 17 October and 9 December 2026, from public job-board APIs (Himalayas, Jobicy,
Remotive) searched for my target roles and countries, and from LinkedIn job-alert emails for my
target roles and cities. They describe what reached me, not the full job market.

## The sample

- 1,334 collected postings; 87 duplicates (same normalized title, company and location) removed,
  leaving **1,247 unique postings**.
- Sources: LinkedIn alert emails 524, Jobicy 431, Himalayas 265, Remotive 27.
- **715 postings have a full description** (all Himalayas and Jobicy, 19 Remotive). LinkedIn alerts
  carry only title, company and location, so skills and years of experience come from the
  715 described postings only; on-site jobs in Egypt are under-represented in those results.
- **473 postings (37.9%, CI 35.3–40.7%) are data / AI roles**; 327 of them have a description.

## How good are the rules? (manual spot check)

I labelled two random samples of 50 titles by hand (`checks/`, `reports/spot_check.csv`):

| Check | Family correct | Data-role precision | Data-role recall |
| --- | --- | --- | --- |
| Round 1: random 50, before fixes | 46 / 50 (92%) | 94.4% (17 / 18) | 100% (17 / 17) |
| Round 2: fresh random 50, after round-1 fixes | 45 / 50 (90%) | 95.0% (19 / 20) | 90.5% (19 / 21) |

The errors from both rounds (sales roles with "AI" in the title, civil / site engineers,
"Data Pipeline" and "Data Governance" engineers, automation testers) were turned into rules and
tests. Round 2 is the honest estimate for unseen titles: about **90% of titles get the right
family**, and about **95% of postings counted as data / AI really are**. Round 2 was measured
before its own fixes, so the current rules are probably a little better, but that has not been
re-measured on a third sample.

## 1. The UAE is reachable, mostly through remote jobs

| Market | Postings open to it | Data / AI | On-site | Remote |
| --- | --- | --- | --- | --- |
| Egypt | 589 | 266 (45.2%) | 242 (81 data / AI) | 347 (185 data / AI) |
| Cyprus | 590 | 263 (44.6%) | 40 (0 data / AI) | 550 (263 data / AI) |
| UAE | 300 | 147 (49.0%) | 0 | 300 (147 data / AI) |

A posting is "open to" a market when it is located there, was returned by that country's search,
or is a remote job open worldwide / across EMEA (and, for Cyprus, across Europe). A remote posting
can be open to several markets.

- Only **17 postings are located in the UAE**, all from Himalayas. The rest of the UAE results are
  remote jobs whose eligibility includes UAE residents (Himalayas 148, Jobicy 143, Remotive 9).
  Before the country searches were added, these were labelled "EMEA" or "Multi-region", which is
  why the earlier version of this project found 0 UAE jobs.
- **No on-site UAE jobs** are in the sample: I have no LinkedIn alerts for UAE cities, and the
  on-site board that covers the UAE (Jooble) needs an API key that is not set up yet.

![Markets](figures/01_markets.png)

## 2. Skills: Python first, AI / LLM second, SQL third

In the 327 described data / AI postings:

| Skill | Postings | % (95% CI) |
| --- | --- | --- |
| Python | 181 | 55.4% (49.9–60.6) |
| LLMs / Generative AI | 115 | 35.2% (30.2–40.5) |
| Machine Learning | 108 | 33.0% (28.2–38.3) |
| SQL | 94 | 28.7% (24.1–33.9) |
| AWS | 62 | 19.0% |
| Statistics | 41 | 12.5% (9.4–16.6) |
| Excel | 21 | 6.4% (4.2–9.6) |
| Power BI | 17 | 5.2% (3.3–8.2) |
| Tableau | 12 | 3.7% (2.1–6.3) |

The overall ranking is driven by the large ML / AI families. **By role family** it looks very
different (`reports/05_skills_by_family.csv`):

- **Data Analyst** (n = 26, indicative only): SQL 73%, Data Analysis 54%, Data Visualization 50%,
  Python 50%, Excel 35%, Looker 35%, Power BI 23%, Tableau 23%.
- **Data Engineer** (n = 38): SQL 71%, Python 68%, ETL 50%, Spark 42%, AWS 39%.
- **Data Scientist** (n = 28, indicative only): Python 96%, Machine Learning 96%, SQL 75%, Statistics 64%.
- **ML / AI Engineer** (n = 100): Python 65%, LLMs / GenAI 61%, Machine Learning 49%, AI Agents 34%.
- **BI / Reporting** has only 5 described postings: too few to say anything.

**By market** the top four are the same everywhere (Python, LLMs / GenAI, Machine Learning, SQL),
because most postings are remote jobs open to all three. SQL appears in 27.4% of Egypt postings
(n = 186), 24.9% of Cyprus (n = 265) and 18.2% of the UAE (n = 148).

![Top skills](figures/02_top_skills.png)
![Skills by family](figures/03_skills_by_family.png)

## 3. Python and SQL go together

- **81.1% of SQL postings also ask for Python** (77 of 94).
- Only 42.1% of Python postings also ask for SQL (77 of 181): Python is also used for ML and
  backend work, while SQL almost never appears without Python.
- With SQL, the next most common companions are Machine Learning 45%, Data Visualization 38%,
  AWS 34% and Data Analysis 34%.

![Python and SQL](figures/05_python_sql_cooccurrence.png)

## 4. AI / LLM skills are everywhere, not only in AI titles

- **59.6% (CI 54.2–64.8%) of described data / AI postings mention an AI / ML skill**, and
  **40.4% (CI 35.2–45.8%) mention LLMs, generative AI, agents or RAG** (n = 327).
- Even outside data roles, 21.4% of software postings mention LLM skills (65 of 304).
- In Data Analyst postings, 6 of 26 (23%) mention LLM skills: indicative only.
- Specific tools are still rare: RAG 21 postings, LangChain 15, n8n 4, Zapier 3, Make 1.

![AI and LLM share](figures/06_ai_llm_share.png)

## 5. Entry-level roles are scarce everywhere

Level comes from the title (164 data / AI postings), then the board's own level field
(116, Himalayas), then years of experience in the description (9). **184 of 473 data / AI
postings (39%) state no level at all.** Shares below are of postings with a known level:

| Market | Level known | Entry | Mid | Senior |
| --- | --- | --- | --- | --- |
| Egypt | 182 of 266 | 16 (8.8%, CI 5.5–13.8) | 52 | 114 (62.6%) |
| Cyprus | 177 of 263 | 13 (7.3%, CI 4.3–12.2) | 62 | 102 (57.6%) |
| UAE | 104 of 147 | 5 (4.8%, CI 2.1–10.8) | 49 | 50 (48.1%) |

- **Years of experience** are stated in only 103 of 327 described data / AI postings (31.5%):
  0–2 years 20, 3–4 years 37, 5+ years 46.
- The UAE has the smallest senior share but also the fewest entry roles; its confidence intervals
  overlap the other markets', so the difference between the three is **not** reliable.

![Level by market](figures/04_level_by_market.png)

## 6. Which markets are most junior-friendly?

Counting data / AI postings that are entry level **or** ask for 2 years or less
(`reports/12_junior_friendly_by_market.csv`):

| Market | Junior-friendly | Out of | Share |
| --- | --- | --- | --- |
| Egypt | 30 | 266 | 11.3% |
| UAE | 17 | 147 | 11.6% |
| Cyprus | 26 | 263 | 9.9% |

All three are around 10–12%, with overlapping intervals: **no market is clearly more
junior-friendly**. Most of these roles are AI data annotation (11 in Egypt, 10 in Cyprus) and
ML / AI engineering; only 3 Egypt, 2 Cyprus and 1 UAE posting are junior Data Analyst roles.

## 7. Salary: too little data

Only **64 of 1,247 postings (5.1%)** publish any salary, and 52 have a structured salary
(Himalayas), split across USD / EUR / PLN and hourly / monthly / annual periods. No group of the
same family, currency and period has more than 10 postings (`reports/10_salary.csv`), so I do not
report salary levels.

## What this means for a Junior Data Analyst applying from Egypt

1. **The analyst pool is small, so widen the search.** Only 21 Data Analyst / BI postings are open
   to Egypt in this sample (16 Data Analyst, 5 BI), and only 3 of them are junior. Data Engineer,
   Data Scientist and AI data annotation roles add more junior openings.
2. **SQL is the core skill for analyst roles** (73% of Data Analyst postings, indicative only),
   and 81% of SQL postings also want Python. SQL + Python is the safest pair to show.
3. **One BI tool is expected, not all of them.** Looker 35%, Power BI 23%, Tableau 23% of analyst
   postings (n = 26). Excel appears in 35%.
4. **AI is becoming a plus even for analysts.** About a quarter of analyst postings and 40% of all
   data / AI postings mention LLM skills: a small project using an LLM on data is a good
   differentiator.
5. **Remote jobs are the way into the UAE and Cyprus.** All 147 UAE data / AI postings in the
   sample are remote; every on-site data role reached me in Egypt.
6. **Postings rarely state the level.** 39% give none, so "no level stated" is worth applying to
   when the skills match.

## Limitations

- **Sample bias:** sources and keywords were chosen for my own search. The mix of roles and
  regions reflects my alerts and the boards' coverage, not the market.
- **Skills and years come only from the 715 described postings**, all from remote boards. On-site
  Egyptian jobs (LinkedIn alerts) have no description.
- **Small groups:** Data Analyst (26 described), Data Scientist (28) and BI / Reporting (5) are
  below 30: their skill shares are indicative only.
- **Keyword rules:** about 90% of titles are classified correctly (spot check above). Skills are
  keyword matches, so "Excel" can match the verb "excel" and "ML" can appear as a generic word.
- **Eligibility is inferred:** a remote job labelled "EMEA" or "Worldwide" is counted as open to
  all three markets, which can overstate access when a company has unstated country limits.
- **Short window:** about 7 weeks, and LinkedIn alerts were imported on one day, so there is no
  trend over time.
