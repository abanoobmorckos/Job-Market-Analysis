"""Charts from the SQL results in reports/*.csv.

Usage:  python analysis/charts.py   (after src/run_queries.py)
Writes: reports/figures/*.png
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"

BLUE = "#2b6cb0"
LIGHT = "#90cdf4"
GREY = "#a0aec0"
DATA_FAMILIES = ["Data Science / ML / AI", "Data Engineering", "Data Analyst / BI",
                 "Python Developer", "Automation"]

plt.rcParams.update({
    "figure.dpi": 120,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titleweight": "bold",
    "axes.titlesize": 12,
})


def read(name):
    return pd.read_csv(REPORTS / f"{name}.csv")


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURES / f"{name}.png", bbox_inches="tight")
    plt.close(fig)
    print(f"saved reports/figures/{name}.png")


def title_families(df):
    df = df.sort_values("postings")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(df["title_family"], df["from_remote_boards"], color=BLUE, label="Remote boards (Jobicy, Remotive)")
    ax.barh(df["title_family"], df["from_linkedin_alerts"], left=df["from_remote_boards"], color=LIGHT,
            label="LinkedIn alert emails")
    for y, (total, share) in enumerate(zip(df["postings"], df["share_pct"])):
        ax.text(total + 4, y, f"{total} ({share}%)", va="center", fontsize=9)
    ax.set_title(f"Postings by job-title family (n = {df['postings'].sum()})")
    ax.set_xlabel("Postings")
    ax.legend(frameon=False, loc="lower right")
    save(fig, "01_title_families")


def regions(df):
    df = df.sort_values("postings")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(df["region"], df["from_remote_boards"], color=BLUE, label="Remote boards (allowed regions)")
    ax.barh(df["region"], df["from_linkedin_alerts"], left=df["from_remote_boards"], color=LIGHT,
            label="LinkedIn alerts (office location)")
    for y, (total, share) in enumerate(zip(df["postings"], df["share_pct"])):
        ax.text(total + 4, y, f"{total} ({share}%)", va="center", fontsize=9)
    ax.set_title("Postings by region")
    ax.set_xlabel("Postings")
    ax.legend(frameon=False, loc="lower right")
    save(fig, "02_regions")


def top_skills(df, n=15):
    df = df.head(n).sort_values("postings")
    colors = [BLUE if s == "base" else GREY for s in df["skill_list"]]
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.barh(df["skill"], df["pct_of_described"], color=colors)
    for y, (pct, count) in enumerate(zip(df["pct_of_described"], df["postings"])):
        ax.text(pct + 0.4, y, f"{pct}% ({count})", va="center", fontsize=9)
    ax.set_title("Top 15 skills in postings with a description")
    ax.set_xlabel("Share of described postings that mention the skill (%)")
    handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=GREY)]
    ax.legend(handles, ["AI Job Hunter skill list", "Added tools"], frameon=False, loc="lower right")
    save(fig, "03_top_skills")


def skills_by_family(df):
    columns = {"python_pct": "Python", "sql_pct": "SQL", "machine_learning_pct": "Machine learning",
               "llm_genai_pct": "LLMs / GenAI", "cloud_pct": "Cloud", "docker_kubernetes_pct": "Docker / K8s",
               "excel_bi_tools_pct": "Excel / BI tools"}
    order = ["Data Science / ML / AI", "Software / Other Engineering"]
    families = df.set_index("title_family").loc[order].reset_index()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    width = 0.38
    x = range(len(columns))
    for i, (color, (_, row)) in enumerate(zip([BLUE, GREY], families.iterrows())):
        values = [row[c] for c in columns]
        ax.bar([p + (i - 0.5) * width for p in x], values, width=width, color=color,
               label=f"{row['title_family']} (n={row['described_postings']})")
    ax.set_xticks(list(x))
    ax.set_xticklabels(columns.values(), rotation=15)
    ax.set_ylabel("Share of described postings (%)")
    ax.set_title("What data/AI roles ask for vs. general software roles")
    ax.legend(frameon=False)
    save(fig, "04_skills_by_family")


def data_roles_by_region(df):
    df = df.set_index("region")
    cols = {"data_science_ml_ai": "Data Science / ML / AI", "data_engineering": "Data Engineering",
            "data_analyst_bi": "Data Analyst / BI", "python_developer": "Python Developer",
            "automation": "Automation"}
    data = df[list(cols)].rename(columns=cols)
    data = data[data.sum(axis=1) > 0].sort_values("Data Science / ML / AI")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    left = pd.Series(0, index=data.index)
    palette = ["#2b6cb0", "#4299e1", "#90cdf4", "#a0aec0", "#cbd5e0"]
    for color, column in zip(palette, data.columns):
        ax.barh(data.index, data[column], left=left, color=color, label=column)
        left += data[column]
    for y, total in enumerate(left):
        ax.text(total + 0.5, y, str(int(total)), va="center", fontsize=9)
    ax.set_title("Data, AI and automation postings by region")
    ax.set_xlabel("Postings")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    save(fig, "05_data_roles_by_region")


def key_numbers():
    """Numbers quoted in the README and findings, computed from the query results."""
    overview = read("01_sample_overview")
    families = read("02_title_family")
    regions_df = read("03_region").set_index("region")
    seniority = read("07_seniority").set_index("title_family")
    by_region = read("04_region_by_family").set_index("region")
    data_cols = ["data_analyst_bi", "data_science_ml_ai", "data_engineering", "python_developer",
                 "automation"]
    total = overview["postings"].sum()
    data_total = families.loc[families["title_family"].isin(DATA_FAMILIES), "postings"].sum()
    rows = [
        ("unique_postings", total),
        ("postings_with_description", overview["with_description"].sum()),
        ("data_ai_automation_postings", data_total),
        ("data_ai_automation_share_pct", round(100 * data_total / total, 1)),
        ("uae_gulf_postings", int(regions_df["postings"].get("UAE / Gulf", 0))),
        ("egypt_data_ai_automation_postings", int(by_region.loc["Egypt", data_cols].sum())),
        ("egypt_postings", int(by_region.loc["Egypt", "total"])),
        ("senior_lead_in_title", int(seniority.loc["ALL", "senior_lead"])),
        ("senior_lead_share_pct", seniority.loc["ALL", "senior_pct"]),
        ("junior_entry_in_title", int(seniority.loc["ALL", "junior_entry"])),
        ("junior_entry_share_pct", round(100 * seniority.loc["ALL", "junior_entry"] / total, 1)),
    ]
    out = pd.DataFrame(rows, columns=["metric", "value"])
    out.to_csv(REPORTS / "key_numbers.csv", index=False)
    print(out.to_string(index=False))


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    title_families(read("02_title_family"))
    regions(read("03_region"))
    top_skills(read("05_top_skills"))
    skills_by_family(read("06_skills_by_family"))
    data_roles_by_region(read("04_region_by_family"))
    key_numbers()


if __name__ == "__main__":
    main()
