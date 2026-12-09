"""Charts, key results with 95% confidence intervals, and the classifier spot check.

Usage:  python analysis/charts.py   (after src/run_queries.py)
Writes: reports/figures/*.png, reports/key_results.csv, reports/spot_check.csv
"""

import math
import sqlite3
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from classify import DATA_FAMILIES  # noqa: E402

REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
CHECKS = ROOT / "checks"
DB_PATH = ROOT / "data" / "job_market.db"

BLUE = "#2b6cb0"
LIGHT = "#90cdf4"
GREY = "#a0aec0"
MARKET_NAMES = {"EG": "Egypt", "AE": "UAE", "CY": "Cyprus"}
SMALL_N = 30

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


def wilson(k, n, z=1.96):
    """95% Wilson score interval for k successes out of n, in percent."""
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (round(100 * (centre - half), 1), round(100 * (centre + half), 1))


# ---------- Charts ----------

def markets_chart(df):
    df = df.assign(name=df["market"].map(MARKET_NAMES)).sort_values("data_ai_roles")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.barh(df["name"], df["remote_data_ai"], color=BLUE, label="Remote, open to residents")
    ax.barh(df["name"], df["onsite_data_ai"], left=df["remote_data_ai"], color=LIGHT,
            label="On-site (LinkedIn alerts)")
    for y, (total, all_) in enumerate(zip(df["data_ai_roles"], df["postings"])):
        ax.text(total + 3, y, f"{total} of {all_} postings", va="center", fontsize=9)
    ax.set_title("Data / AI postings open to each target market")
    ax.set_xlabel("Postings (a remote posting can be open to several markets)")
    ax.set_xlim(0, df["data_ai_roles"].max() * 1.45)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=2)
    save(fig, "01_markets")


def top_skills_chart(df, n=15):
    df = df.head(n).iloc[::-1]
    total = int(df["n_data_ai_described"].iloc[0])
    lows, highs = zip(*(wilson(k, total) for k in df["data_ai_postings"]))
    err = [df["pct_of_data_ai"] - pd.Series(lows, index=df.index),
           pd.Series(highs, index=df.index) - df["pct_of_data_ai"]]
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.barh(df["skill"], df["pct_of_data_ai"], xerr=err, color=BLUE, ecolor="#4a5568", capsize=2)
    for y, (pct, k) in enumerate(zip(df["pct_of_data_ai"], df["data_ai_postings"])):
        ax.text(1, y, f"{pct}% ({k})", va="center", fontsize=8, color="white")
    ax.set_title(f"Top 15 skills in data / AI postings (n = {total}, 95% CI)")
    ax.set_xlabel("Share of described data / AI postings (%)")
    save(fig, "02_top_skills")


def family_heatmap(df):
    skills = ["SQL", "Python", "Excel", "Data Visualization", "Statistics", "Machine Learning",
              "LLMs / Generative AI", "AWS", "Spark"]
    with sqlite3.connect(DB_PATH) as conn:
        flags = pd.read_sql_query("""
            SELECT p.title_family, s.skill, COUNT(*) AS k
            FROM postings p JOIN job_skills s ON s.job_id = p.job_id
            WHERE p.is_data_role = 1 GROUP BY 1, 2""", conn)
        sizes = pd.read_sql_query("""
            SELECT title_family, COUNT(*) AS n FROM postings
            WHERE is_data_role = 1 AND has_description = 1 GROUP BY 1""", conn)
    sizes = sizes[sizes["n"] >= 19].sort_values("n", ascending=False)
    table = flags.pivot(index="title_family", columns="skill", values="k").reindex(
        index=sizes["title_family"], columns=skills).fillna(0)
    pct = table.div(sizes.set_index("title_family")["n"], axis=0) * 100
    fig, ax = plt.subplots(figsize=(10, 4.5))
    im = ax.imshow(pct.values, cmap="Blues", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(len(skills)))
    ax.set_xticklabels(skills, rotation=30, ha="right")
    labels = [f"{f} (n={n})" for f, n in zip(sizes["title_family"], sizes["n"])]
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels)
    for i in range(pct.shape[0]):
        for j in range(pct.shape[1]):
            v = pct.values[i, j]
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8,
                    color="white" if v > 55 else "black")
    ax.set_title("Share of postings mentioning each skill, by role family (%)")
    fig.colorbar(im, ax=ax, fraction=0.03)
    save(fig, "03_skills_by_family")


def level_chart(df):
    df = df.assign(name=df["market"].map(MARKET_NAMES))
    fig, ax = plt.subplots(figsize=(8, 3.6))
    left = pd.Series(0.0, index=df.index)
    for column, color, label in (("entry", "#38a169", "Entry"), ("mid", LIGHT, "Mid"),
                                 ("senior", BLUE, "Senior")):
        share = 100 * df[column] / df["level_known"]
        ax.barh(df["name"], share, left=left, color=color, label=label)
        for y, (l, s) in enumerate(zip(left, share)):
            if s >= 5:
                ax.text(l + s / 2, y, f"{s:.0f}%", ha="center", va="center", fontsize=8)
        left += share
    for y, (known, total) in enumerate(zip(df["level_known"], df["data_ai_postings"])):
        ax.text(101, y, f"level known: {known}/{total}", va="center", fontsize=8)
    ax.set_xlim(0, 125)
    ax.set_title("Seniority of data / AI postings by market (where stated)")
    ax.set_xlabel("% of postings with a known level")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.4, -0.25), ncol=3, fontsize=8)
    save(fig, "04_level_by_market")


def cooccurrence_chart(df):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharex=True)
    for ax, anchor in zip(axes, ["Python", "SQL"]):
        part = df[df["anchor"] == anchor].iloc[::-1]
        n = int(part["anchor_n"].iloc[0])
        ax.barh(part["skill"], part["pct"], color=BLUE)
        for y, (p, k) in enumerate(zip(part["pct"], part["together"])):
            ax.text(p + 1, y, f"{p}% ({k})", va="center", fontsize=8)
        ax.set_title(f"With {anchor} (n = {n})")
        ax.set_xlabel(f"% of {anchor} postings that also mention the skill")
    fig.suptitle("Skills that appear together with Python and SQL (data / AI postings)",
                 fontweight="bold")
    save(fig, "05_python_sql_cooccurrence")


def ai_share_chart(df):
    part = df[df["title_family"].isin(DATA_FAMILIES) & (df["described"] >= 19)]
    part = part.sort_values("llm_pct")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(part["title_family"], part["any_ai_pct"], color=LIGHT, label="Any AI / ML skill")
    ax.barh(part["title_family"], part["llm_pct"], color=BLUE, height=0.45,
            label="LLM / GenAI / agents / RAG")
    for y, (a, n) in enumerate(zip(part["any_ai_pct"], part["described"])):
        ax.text(a + 1, y, f"n={n}", va="center", fontsize=8)
    ax.set_title("How often role families ask for AI and LLM skills")
    ax.set_xlabel("% of described postings")
    ax.legend(frameon=False, loc="lower right", fontsize=8)
    save(fig, "06_ai_llm_share")


# ---------- Key results with confidence intervals ----------

def key_results():
    with sqlite3.connect(DB_PATH) as conn:
        q = lambda sql: conn.execute(sql).fetchone()  # noqa: E731
        total, described = q("SELECT COUNT(*), SUM(has_description) FROM postings")
        data_total, data_described = q(
            "SELECT COUNT(*), SUM(has_description) FROM postings WHERE is_data_role = 1")
        years_stated = q("SELECT COUNT(*) FROM postings WHERE is_data_role = 1 "
                         "AND has_description = 1 AND years_required IS NOT NULL")[0]
        salary_any = q("SELECT SUM(has_salary_text) FROM postings")[0]
        da = conn.execute("""
            SELECT s.skill, COUNT(*) FROM postings p JOIN job_skills s ON s.job_id = p.job_id
            WHERE p.title_family = 'Data Analyst' GROUP BY s.skill""").fetchall()
        da_n = q("SELECT COUNT(*) FROM postings WHERE title_family = 'Data Analyst' "
                 "AND has_description = 1")[0]
        da_eg = q("""SELECT COUNT(*) FROM postings p JOIN posting_markets m ON m.job_id = p.job_id
                     WHERE p.title_family = 'Data Analyst' AND m.market = 'EG'""")[0]
        da_eg_onsite = q("""SELECT COUNT(*) FROM postings p JOIN posting_markets m ON m.job_id = p.job_id
                            WHERE p.title_family = 'Data Analyst' AND m.market = 'EG'
                            AND p.source = 'LinkedIn Email'""")[0]

    rows = []

    def add(metric, k, n, note=""):
        low, high = wilson(k, n) if n else (math.nan, math.nan)
        if n and n < SMALL_N:
            note = (note + "; " if note else "") + f"n < {SMALL_N}: indicative only"
        rows.append({"metric": metric, "k": k, "n": n,
                     "pct": round(100 * k / n, 1) if n else math.nan,
                     "ci95_low": low, "ci95_high": high, "note": note})

    add("postings with a description", described, total)
    add("data / AI roles among all postings", data_total, total)
    markets = read("03_markets").set_index("market")
    for code, name in MARKET_NAMES.items():
        add(f"data / AI roles among postings open to {name}",
            int(markets.loc[code, "data_ai_roles"]), int(markets.loc[code, "postings"]))
    skills = read("04_top_skills").set_index("skill")
    for skill in ["Python", "SQL", "LLMs / Generative AI", "Machine Learning", "Excel", "Power BI",
                  "Tableau", "Statistics"]:
        k = int(skills.loc[skill, "data_ai_postings"]) if skill in skills.index else 0
        add(f"data / AI postings mentioning {skill}", k, int(data_described))
    ai = read("09_ai_llm_share").set_index("title_family")
    add("data / AI postings mentioning any AI / ML skill",
        int(ai.loc["ALL data / AI roles", "any_ai_skill"]), int(ai.loc["ALL data / AI roles", "described"]))
    add("data / AI postings mentioning LLM / GenAI / agents / RAG",
        int(ai.loc["ALL data / AI roles", "llm_skill"]), int(ai.loc["ALL data / AI roles", "described"]))
    levels = read("07_level_by_market").set_index("market")
    for code, name in MARKET_NAMES.items():
        add(f"entry level among {name} data / AI postings with a known level",
            int(levels.loc[code, "entry"]), int(levels.loc[code, "level_known"]))
        add(f"senior among {name} data / AI postings with a known level",
            int(levels.loc[code, "senior"]), int(levels.loc[code, "level_known"]))
    add("described data / AI postings that state years of experience", years_stated, int(data_described))
    add("postings with any salary information", int(salary_any), total)
    da_counts = dict(da)
    for skill in ["SQL", "Data Analysis", "Data Visualization", "Python", "Excel", "Looker",
                  "Power BI", "Tableau"]:
        add(f"Data Analyst postings mentioning {skill}", da_counts.get(skill, 0), da_n)
    rows.append({"metric": "Data Analyst postings open to Egypt", "k": da_eg, "n": None, "pct": None,
                 "ci95_low": None, "ci95_high": None,
                 "note": f"{da_eg_onsite} on-site in Egypt, {da_eg - da_eg_onsite} remote"})

    out = pd.DataFrame(rows)
    out.to_csv(REPORTS / "key_results.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_colwidth", 70):
        print(out.to_string(index=False))


def spot_check():
    rows = []
    for name, note in (("spot_check_round1", "random 50, rules before fixes"),
                       ("spot_check_round2", "fresh random 50, after round-1 fixes")):
        df = pd.read_csv(CHECKS / f"{name}.csv")
        pred_data = df["predicted"].isin(DATA_FAMILIES)
        true_data = df["manual_label"].isin(DATA_FAMILIES)
        correct = int((df["predicted"] == df["manual_label"]).sum())
        tp = int((pred_data & true_data).sum())
        rows.append({
            "check": name, "note": note, "n": len(df),
            "family_correct": correct, "family_accuracy_pct": round(100 * correct / len(df), 1),
            "data_role_predicted": int(pred_data.sum()), "data_role_true": int(true_data.sum()),
            "data_role_precision_pct": round(100 * tp / pred_data.sum(), 1),
            "data_role_recall_pct": round(100 * tp / true_data.sum(), 1),
        })
    out = pd.DataFrame(rows)
    out.to_csv(REPORTS / "spot_check.csv", index=False)
    print(out.to_string(index=False))


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    markets_chart(read("03_markets"))
    top_skills_chart(read("04_top_skills"))
    family_heatmap(read("05_skills_by_family"))
    level_chart(read("07_level_by_market"))
    cooccurrence_chart(read("08_python_sql_cooccurrence"))
    ai_share_chart(read("09_ai_llm_share"))
    key_results()
    spot_check()


if __name__ == "__main__":
    main()
