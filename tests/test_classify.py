"""Tests for the rules in src/classify.py. Run with:  pytest -q"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from classify import extract_skills, normalize, region, seniority, title_family  # noqa: E402


# ---------- normalize / extract_skills ----------

def test_normalize_removes_html_and_punctuation():
    assert normalize("<p>Python, SQL &amp; AWS!</p>") == " python sql aws "


def test_normalize_handles_missing_text():
    assert normalize(None) == "  "
    assert normalize(float("nan")) == "  "


def test_finds_skills_and_aliases():
    text = "We use Python, scikit-learn and large language models on AWS."
    skills = extract_skills(text)
    assert {"Python", "Scikit-learn", "LLMs / Generative AI", "AWS"} <= set(skills)


def test_whole_words_only():
    # "ml" inside "html", "java" inside "javascript", "git" inside "digital"
    skills = extract_skills("HTML pages written in JavaScript for a digital agency")
    assert "Machine Learning" not in skills
    assert "Java" not in skills
    assert "Git" not in skills
    assert "JavaScript" in skills


def test_skill_counted_once():
    assert extract_skills("python python PYTHON").count("Python") == 1


def test_html_description():
    assert extract_skills("<li>Experience with <b>Power BI</b> and Excel</li>") == ["Excel", "Power BI"]


def test_no_skills():
    assert extract_skills("Friendly team, great coffee") == []


# ---------- title_family ----------

@pytest.mark.parametrize("title, family", [
    ("Junior Data Analyst", "Data Analyst / BI"),
    ("BI Reporting Developer", "Data Analyst / BI"),
    ("Senior AI Engineer", "Data Science / ML / AI"),
    ("Machine Learning Engineer", "Data Science / ML / AI"),
    ("AI & Automation Engineer", "Automation"),
    ("Senior Data Engineer", "Data Engineering"),
    ("Python Engineer", "Python Developer"),
    ("Senior Back-end Developer", "Software / Other Engineering"),
    ("Package Delivery Driver", "Other (non-tech)"),
    ("Maintenance Technician", "Other (non-tech)"),  # "ai" inside a word must not match
])
def test_title_family(title, family):
    assert title_family(title) == family


# ---------- seniority ----------

@pytest.mark.parametrize("title, level", [
    ("Senior Data Scientist", "Senior / Lead"),
    ("Tech Lead Full-Stack Engineer", "Senior / Lead"),
    ("Junior Python Developer", "Junior / Entry"),
    ("Data Analyst", "Not stated"),
    ("International Sales Analyst", "Not stated"),  # "intern" inside a word
])
def test_seniority(title, level):
    assert seniority(title) == level


# ---------- region ----------

@pytest.mark.parametrize("location, expected", [
    ("Cairo, Egypt", "Egypt"),
    ("Qesm 2nd New Cairo", "Egypt"),
    ("Larnaca, Cyprus", "Cyprus"),
    ("Nicosia", "Cyprus"),
    ("Dubai", "UAE / Gulf"),
    ("Amsterdam", "Europe / EMEA"),
    ("EMEA", "Europe / EMEA"),
    ("Irvine, CA", "North America"),
    ("Mississauga, ON", "North America"),
    ("Anywhere", "Worldwide"),
    ("EMEA,  LATAM,  Canada,  USA", "Multi-region"),
    ("6 school alumni", "Unknown"),
    ("CA$19-CA$20 / hour", "Unknown"),
    ("", "Unknown"),
])
def test_region(location, expected):
    assert region(location) == expected
