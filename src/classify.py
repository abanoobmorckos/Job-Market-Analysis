"""Rules that turn raw job fields into analysis categories.

All matching is on whole words of a normalized text (lowercase, punctuation -> spaces),
so "ai" does not match inside "maintain" and "bi" does not match inside "bilingual".
"""

import html
import re

# ---------- Skills ----------

# Base list: the same skills and aliases as the AI Job Hunter matcher (job_matcher.py),
# except the alias "tf" for TensorFlow, which matched unrelated text.
BASE_SKILLS = {
    "Artificial Intelligence": ["artificial intelligence"],
    "AI Automation": ["ai automation", "ai workflow automation", "artificial intelligence automation"],
    "Machine Learning": ["ml", "machine learning"],
    "Deep Learning": ["deep learning", "neural networks", "neural network"],
    "Computer Vision": ["computer vision", "image classification", "object detection", "image recognition"],
    "Natural Language Processing": ["nlp", "natural language processing"],
    "Python": ["python", "python programming"],
    "SQL": ["sql", "structured query language"],
    "TensorFlow": ["tensorflow"],
    "Keras": ["keras"],
    "Scikit-learn": ["scikit learn", "sklearn"],
    "Data Analysis": ["data analysis", "data analytics", "data analyst"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "MySQL": ["mysql"],
    "Java": ["java"],
    "Matplotlib": ["matplotlib"],
    "Seaborn": ["seaborn"],
    "Plotly": ["plotly"],
    "Git": ["git"],
    "GitHub": ["github"],
}

# Extra tools that are common in data and AI job ads but missing from the base list
EXTRA_SKILLS = {
    "LLMs / Generative AI": ["llm", "llms", "large language model", "large language models",
                             "generative ai", "genai", "gen ai"],
    "PyTorch": ["pytorch"],
    "Excel": ["excel"],
    "Power BI": ["power bi", "powerbi"],
    "Tableau": ["tableau"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "Google Cloud": ["gcp", "google cloud"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "Spark": ["spark", "pyspark"],
    "Airflow": ["airflow"],
    "PostgreSQL": ["postgresql", "postgres"],
    "JavaScript": ["javascript"],
    "TypeScript": ["typescript"],
}

SKILLS = {**BASE_SKILLS, **EXTRA_SKILLS}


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


def extract_skills(text, skills=SKILLS):
    """Return the sorted list of skills mentioned in the text."""
    norm = normalize(text)
    return sorted(skill for skill, aliases in skills.items()
                  if any(has_phrase(norm, normalize(a).strip()) for a in aliases))


# ---------- Title family ----------

# Checked in this order; the first family with a matching phrase wins.
TITLE_FAMILIES = [
    ("Automation", ["automation"]),
    ("Data Science / ML / AI", ["data scientist", "data science", "machine learning", "ml", "ai",
                                "artificial intelligence", "llm", "genai", "deep learning", "nlp",
                                "computer vision", "mlops"]),
    ("Data Engineering", ["data engineer", "data engineering", "analytics engineer", "etl",
                          "data platform"]),
    ("Data Analyst / BI", ["data analyst", "analyst", "business intelligence", "bi", "power bi",
                           "reporting", "analytics", "insights"]),
    ("Python Developer", ["python"]),
    ("Software / Other Engineering", ["software", "developer", "backend", "back end", "frontend",
                                      "front end", "full stack", "fullstack", "devops", "engineer",
                                      "engineering", "sre", "programmer"]),
]
OTHER_FAMILY = "Other (non-tech)"


def title_family(title):
    norm = normalize(title)
    for family, phrases in TITLE_FAMILIES:
        if any(has_phrase(norm, p) for p in phrases):
            return family
    return OTHER_FAMILY


# ---------- Seniority ----------

SENIOR_WORDS = ["senior", "sr", "lead", "staff", "principal", "manager", "head", "director", "chief",
                "vp", "architect"]
JUNIOR_WORDS = ["junior", "jr", "intern", "internship", "graduate", "entry level", "trainee"]


def seniority(title):
    norm = normalize(title)
    if any(has_phrase(norm, w) for w in SENIOR_WORDS):
        return "Senior / Lead"
    if any(has_phrase(norm, w) for w in JUNIOR_WORDS):
        return "Junior / Entry"
    return "Not stated"


# ---------- Region ----------

REGION_KEYWORDS = {
    "Egypt": ["egypt", "cairo", "giza", "alexandria", "qesm", "nasr city", "nasser city", "heliopolis",
              "maadi", "ad duqqi", "6th of october", "10th of ramadan", "badr city", "markaz"],
    "Cyprus": ["cyprus", "nicosia", "limassol", "larnaca", "paphos", "kellakiou", "latsia",
               "strovolos", "paralimni", "pano lefkaron"],
    "UAE / Gulf": ["uae", "united arab emirates", "dubai", "abu dhabi", "sharjah", "saudi arabia",
                   "qatar"],
    "Europe / EMEA": [
        "europe", "european", "emea", "uk", "united kingdom", "ireland", "spain", "poland", "germany",
        "france", "austria", "sweden", "portugal", "netherlands", "holland", "hungary", "czechia",
        "romania", "bulgaria", "belgium", "slovakia", "slovenia", "italy", "ukraine", "switzerland",
        "norway", "iceland", "denmark", "finland", "greece", "croatia", "lithuania",
        # Dutch towns found in the LinkedIn alerts
        "amsterdam", "rotterdam", "the hague", "den haag", "utrecht", "leiden", "delft", "gouda",
        "dordrecht", "zaandam", "almere", "amersfoort", "amstelveen", "hilversum", "zoetermeer",
        "schiedam", "nieuwkoop", "alphen aan den rijn", "landsmeer", "hillegom", "alblasserdam",
        "barendrecht", "beverwijk", "bleskensgraaf", "bodegraven", "giessendam", "gorinchem",
        "harmelen", "hoge rijndijk", "ijmuiden", "katwijk aan de rijn", "leerdam", "moerkapelle",
        "naarden", "nieuw vennep", "pijnacker", "ridderkerk", "roelofarendsveen", "sassenheim",
        "schoonrewoerd", "velsen noord", "waddinxveen", "weesp", "westzaan",
    ],
    "North America": ["usa", "united states", "canada", "northern america", "california",
                      "san francisco", "los angeles", "toronto"],
    "Rest of world": ["latam", "apac", "americas", "brazil", "mexico", "argentina", "australia",
                      "new zealand", "singapore", "israel", "china", "japan", "india", "hong kong",
                      "malaysia", "philippines", "thailand", "vietnam", "south korea", "costa rica",
                      "turkiye", "turkey", "alaminos"],
}
# US state / Canadian province codes, only trusted as the last part ("Irvine, CA")
NORTH_AMERICA_CODES = {"CA", "ON", "TX"}
WORLDWIDE_WORDS = ["anywhere", "worldwide"]
# Values that are not locations (parsing leftovers from alert emails)
NOT_A_LOCATION = ["alumni", "hour", "month"]


def region_of_part(part):
    if part.strip().upper() in NORTH_AMERICA_CODES:
        return "North America"
    norm = normalize(part)
    for region, words in REGION_KEYWORDS.items():
        if any(has_phrase(norm, w) for w in words):
            return region
    return None


def region(location):
    """Map a location string to one region. Lists that span several regions -> 'Multi-region'."""
    norm = normalize(location)
    if norm.strip() == "" or any(has_phrase(norm, w) for w in NOT_A_LOCATION):
        return "Unknown"
    if any(has_phrase(norm, w) for w in WORLDWIDE_WORDS):
        return "Worldwide"
    parts = [p for p in re.split(r"[,;]", location) if p.strip()]
    # "Cairo, Egypt" or "Mississauga, ON" are one place written in two parts
    whole = region_of_part(location)
    regions = {region_of_part(p) for p in parts}
    regions.discard(None)
    if len(regions) == 1:
        return regions.pop()
    if len(regions) > 1:
        return "Multi-region"
    return whole or "Other / Unknown"
