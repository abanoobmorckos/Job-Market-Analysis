"""Tests for the rules in src/classify.py, src/regions.py and the salary parser. Run: pytest -q"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from classify import (  # noqa: E402
    extract_skills, level, markets, normalize, title_family, years_required,
)
from prepare_data import parse_salary  # noqa: E402
from regions import normalize_region  # noqa: E402


# ---------- normalize / extract_skills ----------

def test_normalize_removes_html_and_punctuation():
    assert normalize("<p>Python, SQL &amp; AWS!</p>") == " python sql aws "


def test_normalize_handles_missing_text():
    assert normalize(None) == "  "
    assert normalize(float("nan")) == "  "


def test_finds_skills_and_aliases():
    text = "Python, scikit-learn, LangChain and large language models on AWS; dashboards in Power BI."
    assert {"Python", "Scikit-learn", "LangChain", "LLMs / Generative AI", "AWS", "Power BI",
            "Data Visualization"} <= set(extract_skills(text))


def test_whole_words_only():
    # "ml" in "html", "java" in "javascript", "git" in "digital", "rag" in "storage", "dax" in "daxter"
    skills = extract_skills("HTML pages in JavaScript for a digital storage company, Daxter Ltd")
    for wrong in ["Machine Learning", "Java", "Git", "RAG", "DAX"]:
        assert wrong not in skills
    assert "JavaScript" in skills


def test_make_only_as_the_tool():
    assert "Make" not in extract_skills("You will make dashboards")
    assert "Make" in extract_skills("Automations in Make.com and n8n")
    assert "n8n" in extract_skills("Automations in Make.com and n8n")


def test_skill_counted_once():
    assert extract_skills("python python PYTHON").count("Python") == 1


def test_no_skills():
    assert extract_skills("Friendly team, great coffee") == []


# ---------- title_family ----------

@pytest.mark.parametrize("title, family", [
    ("Junior Data Analyst", "Data Analyst"),
    ("Senior Business Analyst", "Data Analyst"),
    ("BI Reporting Developer", "BI / Reporting"),
    ("Data Scientist (Generative AI)", "Data Scientist"),
    ("Machine Learning Engineer", "ML / AI Engineer"),
    ("Senior AI Engineer", "ML / AI Engineer"),
    ("AI & Automation Engineer", "AI & Automation"),
    ("QA Automation Engineer", "Software / Other Engineering"),
    ("Senior Automation Tester - Python/Pytest", "Software / Other Engineering"),
    ("Senior Data Engineer", "Data Engineer"),
    ("Senior Software Engineer, Data Pipeline", "Data Engineer"),
    ("AI Trainers Network - Polish", "AI Data Annotation"),
    ("AI Training Specialist - Chemistry Expert", "AI Data Annotation"),
    ("Python Engineer", "Python Developer"),
    ("Senior Back-end Developer", "Software / Other Engineering"),
    ("Sales Development Representative - Enterprise AI", "Other (non-tech)"),
    ("Site Engineer", "Other (non-tech)"),
    ("Package Delivery Driver", "Other (non-tech)"),
    ("Maintenance Technician", "Other (non-tech)"),  # "ai" inside a word must not match
])
def test_title_family(title, family):
    assert title_family(title) == family


# ---------- years and level ----------

@pytest.mark.parametrize("text, years", [
    ("3+ years of experience with SQL", 3),
    ("2-4 years of professional experience", 2),
    ("At least 5 years relevant experience; 2 years of experience with AWS", 5),
    ("<li>1 year of hands-on experience</li>", 1),
    ("We have 20 years of experience in the market", None),   # above 15: ignored as noise
    ("Founded 10 years ago", None),                           # no "experience"
    (None, None),
])
def test_years_required(text, years):
    assert years_required(text) == years


@pytest.mark.parametrize("title, field, years, expected", [
    ("Senior Data Analyst", "Entry-level", 1, ("Senior", "title")),
    ("Data Analyst", "Entry-level", 5, ("Entry", "source field")),
    ("Data Analyst", "Mid-level, Senior", None, ("Mid", "source field")),
    ("Data Analyst", None, 2, ("Entry", "years in description")),
    ("Data Analyst", None, 6, ("Senior", "years in description")),
    ("Data Analyst", None, None, ("Unknown", "not stated")),
    ("International Data Analyst", None, None, ("Unknown", "not stated")),  # not "intern"
])
def test_level(title, field, years, expected):
    assert level(title, field, years) == expected


# ---------- markets ----------

@pytest.mark.parametrize("region, location, search_country, source, expected", [
    ("Egypt", "Cairo, Egypt", None, "LinkedIn Email", ["EG"]),
    ("UAE", "United Arab Emirates", "AE", "Himalayas", ["AE"]),
    ("Multi-region", "Multi-country (129 countries)", "AE,CY,EG", "Himalayas", ["AE", "CY", "EG"]),
    ("EMEA", "EMEA", None, "Jobicy", ["AE", "CY", "EG"]),
    ("Worldwide", "Anywhere", None, "Jobicy", ["AE", "CY", "EG"]),
    ("Europe", "Germany, Spain", None, "Jobicy", ["CY"]),
    ("Europe", "Amsterdam", None, "LinkedIn Email", []),
    ("Multi-region", "UK, UAE, USA", None, "Jobicy", ["AE"]),
    ("North America", "Irvine, CA", None, "LinkedIn Email", []),
])
def test_markets(region, location, search_country, source, expected):
    assert markets(region, location, search_country, source) == expected


# ---------- region and salary ----------

@pytest.mark.parametrize("location, expected", [
    ("Dubai", "UAE"), ("Cairo, Egypt", "Egypt"), ("Larnaca, Cyprus", "Cyprus"),
    ("EMEA", "EMEA"), ("Anywhere", "Worldwide"), ("Irvine, CA", "North America"),
    ("EMEA,  LATAM,  Canada,  USA", "Multi-region"), ("6 school alumni", "Unknown"),
])
def test_region(location, expected):
    assert normalize_region(location) == expected


def test_parse_salary():
    assert parse_salary("USD 40000-60000 per annual") == ("USD", 40000.0, 60000.0, "annual")
    assert parse_salary("USD -80 per hourly") == ("USD", 80.0, 80.0, "hourly")
    assert parse_salary("$170k - $200k") is None
    assert parse_salary(None) is None
