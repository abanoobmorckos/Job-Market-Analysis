"""Rules that turn raw job fields into analysis categories.

All matching is on whole words of a normalized text (lowercase, punctuation -> spaces),
so "ai" does not match inside "maintain" and "bi" does not match inside "bilingual".
"""

import html
import re

# ---------- Text ----------


def normalize(text):
    """Lowercase, remove HTML tags and entities, turn punctuation into spaces, pad with spaces."""
    text = html.unescape(text if isinstance(text, str) else "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#]+", " ", text)
    return f" {text.strip()} "


def has_phrase(normalized_text, phrase):
    """True if the phrase appears as whole words in an already normalized text."""
    return f" {phrase} " in normalized_text


def has_any(normalized_text, phrases):
    return any(has_phrase(normalized_text, p) for p in phrases)


# ---------- Skills ----------

# skill -> (group, aliases). Groups are used for the "AI / LLM" share and the charts.
SKILLS = {
    # Languages and core data skills
    "Python": ("Programming", ["python"]),
    "SQL": ("Data", ["sql", "structured query language", "t sql", "tsql", "pl sql", "plsql"]),
    "R": ("Programming", ["r programming", "rstudio", "r language", "tidyverse"]),
    "Java": ("Programming", ["java"]),
    "JavaScript": ("Programming", ["javascript"]),
    "TypeScript": ("Programming", ["typescript"]),
    "Excel": ("BI tools", ["excel", "microsoft excel", "ms excel", "vba"]),
    "Google Sheets": ("BI tools", ["google sheets"]),
    "Statistics": ("Data", ["statistics", "statistical analysis", "statistical modeling",
                            "hypothesis testing", "a b testing", "ab testing"]),
    "Data Analysis": ("Data", ["data analysis", "data analytics"]),
    "Data Visualization": ("BI tools", ["data visualization", "data visualisation", "dashboards",
                                        "dashboard"]),
    # BI tools
    "Power BI": ("BI tools", ["power bi", "powerbi"]),
    "DAX": ("BI tools", ["dax"]),
    "Power Query": ("BI tools", ["power query"]),
    "Tableau": ("BI tools", ["tableau"]),
    "Looker": ("BI tools", ["looker", "looker studio"]),
    # Data engineering
    "dbt": ("Data engineering", ["dbt"]),
    "Airflow": ("Data engineering", ["airflow"]),
    "Spark": ("Data engineering", ["spark", "pyspark"]),
    "Snowflake": ("Data engineering", ["snowflake"]),
    "BigQuery": ("Data engineering", ["bigquery", "big query"]),
    "ETL": ("Data engineering", ["etl", "elt"]),
    "PostgreSQL": ("Data engineering", ["postgresql", "postgres"]),
    "MySQL": ("Data engineering", ["mysql"]),
    # Python data libraries
    "Pandas": ("Python libraries", ["pandas"]),
    "NumPy": ("Python libraries", ["numpy"]),
    "Scikit-learn": ("Python libraries", ["scikit learn", "sklearn"]),
    "PyTorch": ("Python libraries", ["pytorch"]),
    "TensorFlow": ("Python libraries", ["tensorflow", "keras"]),
    # AI / LLM
    "Machine Learning": ("AI / LLM", ["machine learning", "ml"]),
    "Deep Learning": ("AI / LLM", ["deep learning", "neural network", "neural networks"]),
    "NLP": ("AI / LLM", ["nlp", "natural language processing"]),
    "Computer Vision": ("AI / LLM", ["computer vision", "image recognition", "object detection"]),
    "LLMs / Generative AI": ("AI / LLM", ["llm", "llms", "large language model",
                                          "large language models", "generative ai", "genai",
                                          "gen ai", "gpt", "openai", "prompt engineering"]),
    "RAG": ("AI / LLM", ["rag", "retrieval augmented generation", "vector database",
                         "vector databases"]),
    "LangChain": ("AI / LLM", ["langchain", "langgraph", "llamaindex"]),
    "Ollama": ("AI / LLM", ["ollama"]),
    "AI Agents": ("AI / LLM", ["ai agent", "ai agents", "agentic"]),
    # Automation tools
    "n8n": ("Automation", ["n8n"]),
    "Make": ("Automation", ["make com", "integromat"]),
    "Zapier": ("Automation", ["zapier"]),
    "RPA": ("Automation", ["rpa", "robotic process automation", "uipath"]),
    # Cloud and deployment
    "AWS": ("Cloud / DevOps", ["aws", "amazon web services"]),
    "Azure": ("Cloud / DevOps", ["azure"]),
    "Google Cloud": ("Cloud / DevOps", ["gcp", "google cloud"]),
    "Docker": ("Cloud / DevOps", ["docker"]),
    "Kubernetes": ("Cloud / DevOps", ["kubernetes", "k8s"]),
    "Git": ("Cloud / DevOps", ["git", "github", "gitlab"]),
}
SKILL_GROUP = {skill: group for skill, (group, _) in SKILLS.items()}
_SKILL_ALIASES = {skill: [normalize(a).strip() for a in aliases]
                  for skill, (_, aliases) in SKILLS.items()}


def extract_skills(text):
    """Return the sorted list of skills mentioned in the text."""
    norm = normalize(text)
    return sorted(skill for skill, aliases in _SKILL_ALIASES.items() if has_any(norm, aliases))


# ---------- Title family ----------

DATA_FAMILIES = ["Data Analyst", "BI / Reporting", "Data Scientist", "ML / AI Engineer",
                 "AI & Automation", "Data Engineer", "AI Data Annotation", "Python Developer"]

_QA = ["qa", "test", "tester", "testing", "sdet", "quality assurance", "quality"]
_AI = ["ai", "artificial intelligence", "llm", "llms", "genai", "gen ai", "generative ai"]


# Non-tech roles whose titles mention AI, data or "engineer" (found in the spot check)
_NON_TECH = ["sales", "sales development", "account executive", "account manager",
             "business development", "recruiter", "marketing", "release train engineer",
             "civil engineer", "mechanical engineer", "electrical engineer", "site engineer",
             "ff e engineer", "process engineer", "chemical engineer", "structural engineer",
             "hvac", "maintenance engineer", "fiber optic engineer"]


def title_family(title):
    """One family per title. Rules are checked in order; the first match wins."""
    t = normalize(title)
    if has_any(t, ["annotation", "annotator", "rater", "ai trainer", "ai trainers", "ai tutor",
                   "ai training", "labeling", "labelling", "language model analyst"]):
        return "AI Data Annotation"
    if has_any(t, _NON_TECH):
        return "Other (non-tech)"
    if has_any(t, ["automation", "rpa", "n8n", "zapier"]) and not has_any(t, _QA):
        return "AI & Automation"
    if has_any(t, ["data scientist", "data science", "applied scientist"]):
        return "Data Scientist"
    if has_any(t, ["data engineer", "data engineering", "analytics engineer", "etl",
                   "data platform", "data architect", "data pipeline", "data governance",
                   "data warehouse"]):
        return "Data Engineer"
    if has_any(t, ["machine learning", "ml", "mlops", "deep learning", "nlp", "computer vision",
                   "research scientist"] + _AI):
        return "ML / AI Engineer"
    if has_any(t, ["business intelligence", "bi", "power bi", "tableau", "reporting",
                   "dashboard"]):
        return "BI / Reporting"
    if has_any(t, ["data analyst", "data analytics", "analytics", "product analyst",
                   "business analyst", "insights analyst", "data analysis"]):
        return "Data Analyst"
    if has_any(t, ["python"]) and not has_any(t, _QA):
        return "Python Developer"
    if has_any(t, ["software", "developer", "backend", "back end", "frontend", "front end",
                   "full stack", "fullstack", "devops", "engineer", "engineering", "sre",
                   "programmer", "architect", "database administrator", "dba", "tester", "qa", "sdet"]):
        return "Software / Other Engineering"
    return "Other (non-tech)"


# ---------- Level (seniority) ----------

SENIOR_WORDS = ["senior", "sr", "lead", "staff", "principal", "manager", "head", "director",
                "chief", "vp", "architect", "expert"]
JUNIOR_WORDS = ["junior", "jr", "intern", "internship", "graduate", "entry level", "trainee",
                "apprentice", "no experience"]

_YEARS = re.compile(
    r"(\d{1,2})\s*(?:\+|plus)?\s*(?:(?:-|–|to)\s*\d{1,2}\s*)?\+?\s*(?:years?|yrs?)"
    r"(?:\s+of)?(?:\s+[\w-]+){0,4}?\s+(?:experience|exp)\b",
    re.IGNORECASE,
)


def years_required(description):
    """Largest 'N years ... experience' requirement in the text (lower bound of a range),
    or None. Values above 15 are ignored as noise."""
    text = html.unescape(description if isinstance(description, str) else "")
    text = re.sub(r"<[^>]+>", " ", text)
    values = [int(m) for m in _YEARS.findall(text) if 0 <= int(m) <= 15]
    return max(values) if values else None


def title_level(title):
    t = normalize(title)
    if has_any(t, SENIOR_WORDS):
        return "Senior"
    if has_any(t, JUNIOR_WORDS):
        return "Entry"
    return None


def source_level(experience_field):
    """Level from the source's own field (Himalayas: 'Entry-level', 'Mid-level', 'Senior'...)."""
    t = normalize(experience_field)
    if has_any(t, ["entry level", "internship", "junior"]):
        return "Entry"
    if has_any(t, ["mid level"]):
        return "Mid"
    if has_any(t, ["senior", "manager", "director", "executive", "lead"]):
        return "Senior"
    return None


def years_level(years):
    if years is None:
        return None
    if years <= 2:
        return "Entry"
    if years <= 4:
        return "Mid"
    return "Senior"


def level(title, experience_field, years):
    """Return (level, how it was found). Title first, then the source field, then years."""
    for found, how in ((title_level(title), "title"),
                       (source_level(experience_field), "source field"),
                       (years_level(years), "years in description")):
        if found:
            return found, how
    return "Unknown", "not stated"


# ---------- Markets ----------

TARGET_MARKETS = {"EG": "Egypt", "AE": "UAE", "CY": "Cyprus"}
REMOTE_SOURCES = {"Jobicy", "Remotive", "Himalayas"}
# Remote jobs in these regions are open to residents of every target country
OPEN_TO_ALL = {"Worldwide", "EMEA"}
_COUNTRY_WORDS = {"EG": ["egypt"], "AE": ["uae", "united arab emirates"], "CY": ["cyprus"]}


def markets(region, location, search_country, source):
    """Target markets (EG, AE, CY) a posting is open to.

    A posting is open to a market when:
    - it is located there (region), or
    - a search for that country returned it (search_country), or
    - it is a remote job open worldwide or across EMEA, or
    - its location list names the country, or
    - (Cyprus only) it is a remote job open across Europe, since Cyprus is in the EU.
    """
    found = set()
    codes = {c for c in (search_country if isinstance(search_country, str) else "").split(",") if c}
    loc = normalize(location)
    for code, name in TARGET_MARKETS.items():
        if region == name or code in codes:
            found.add(code)
        elif source in REMOTE_SOURCES and region in OPEN_TO_ALL:
            found.add(code)
        elif has_any(loc, _COUNTRY_WORDS[code]):
            found.add(code)
        elif code == "CY" and source in REMOTE_SOURCES and region == "Europe":
            found.add(code)
    return sorted(found)
