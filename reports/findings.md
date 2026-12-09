# Findings: what my job-search sample says about the market

All numbers come from the scripts in this repository (`reports/*.csv`).

**Read this first: this is a sample, not the whole market.** The postings were collected by my
own job-hunting pipeline ([AI Job Hunter](https://github.com/abanoobmorckos/AI-Job-Hunter))
between 17 October and 9 December 2026, from three sources: two remote-job boards (Jobicy,
Remotive) searched with my target keywords, and LinkedIn job-alert emails set up for my
target roles and cities. The numbers describe what reached me, not the full job market.

## The sample

- 1,000 collected postings; 79 duplicates (same title, company and location) removed, leaving **921 unique postings**.
- 526 come from LinkedIn alert emails, 368 from Jobicy and 27 from Remotive.
- Only **386 postings have a full description** (all Jobicy, 18 Remotive). LinkedIn alerts carry only title, company and location, so the skill analysis uses the 386 described postings only.

## 1. Data and AI roles are a minority of what arrives

- Software / other engineering: 397 postings (43.1%); non-tech roles: 312 (33.9%).
- Data, AI and automation roles together: **212 postings (23.0%)**. Data Science / ML / AI is the largest of these with 141 (15.3%); Data Engineering 24, Data Analyst / BI 23, Python Developer 16, Automation 8.
- Many LinkedIn alerts were for unrelated jobs (drivers, warehouse, customer service), which shows the alerts need tighter filters.

![Title families](figures/01_title_families.png)

## 2. Where the jobs are

- Europe / EMEA: 323 postings (35.1%), mostly remote-board jobs open to European residents.
- **Egypt: 244 (26.5%)**, all from LinkedIn alerts; 80 of them are data, AI or automation roles.
- North America: 159 (17.3%); multi-region remote: 84; worldwide remote: 59; Cyprus: 41.
- **UAE / Gulf: 0** postings in this sample, even though it is one of my target locations. UAE appears only inside some long multi-country lists. The alerts for this region need to be checked.

![Regions](figures/02_regions.png)
![Data roles by region](figures/05_data_roles_by_region.png)

## 3. Skills employers ask for (386 described postings)

| Rank | Skill | Postings | % of described |
| --- | --- | --- | --- |
| 1 | Python | 137 | 35.5% |
| 2 | Kubernetes | 93 | 24.1% |
| 3 | TypeScript | 76 | 19.7% |
| 4 | PostgreSQL | 67 | 17.4% |
| 5 | AWS | 62 | 16.1% |
| 6 | SQL | 60 | 15.5% |
| 7 | LLMs / Generative AI | 53 | 13.7% |
| 8 | Machine Learning | 49 | 12.7% |
| 9 | Docker | 45 | 11.7% |
| 10 | JavaScript | 43 | 11.1% |

- In the 45 described **Data Science / ML / AI** postings: Python 66.7%, LLMs / Generative AI **64.4%**, machine learning 33.3%, cloud 26.7%, SQL 22.2%, Excel / BI tools 20.0%.
- Libraries such as pandas, NumPy and scikit-learn appear in only 1 posting each: job ads name languages and platforms, not libraries.

![Top skills](figures/03_top_skills.png)
![Skills by family](figures/04_skills_by_family.png)

## 4. Seniority

- 295 titles (32.0%) say Senior, Lead, Staff, Manager or similar; only **21 (2.3%)** say Junior, Entry, Graduate, Intern or Trainee. 605 state no level.

## What I take from it

1. **Python plus LLM skills is the strongest combination for AI roles**: two thirds of the described AI postings mention each. My next project should show practical LLM work.
2. **Cloud and containers matter beyond pure data work**: AWS, Docker and Kubernetes appear in 12-24% of described postings. A small deployed project (Docker, one cloud service) would cover this gap.
3. **Egypt is where the data and AI roles reach me**: 80 data, AI or automation postings, against 0 in the UAE. Alerts for the UAE and stricter role filters are the first things to fix in the pipeline.

## Limits

- Sample bias: the sources and keywords were chosen for my own search, so the mix of roles and regions reflects my alerts, not the market.
- Skills come from descriptions only (386 of 921 postings), and these are all remote-board jobs. **None of the 23 Data Analyst / BI postings has a description**, so this sample says nothing about skills for analyst roles.
- Skill, title and region matching is keyword-based. For example, "iOS Developer - AI Finance Agent" counts as an AI role because the title mentions AI, and "Excel" can match the verb "excel".
- The time window is short (about 7 weeks) and LinkedIn alerts were imported on a single day, so trends over time cannot be measured.
