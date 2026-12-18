import os
import re
import warnings
import joblib
import numpy as np
import pandas as pd

from typing import Optional
from xml.sax.saxutils import escape as xml_escape

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from sklearn.metrics.pairwise import cosine_similarity

from services.live_research import (
    build_search_query,
    fetch_research_papers,
    fetch_live_patents,
    generate_idea_suggestions
)

from services.spec_drafter import build_specification_draft, default_build_steps

from services.llm_service import generate_llm_analysis

from services.jurisdiction import (
    resolve_country,
    get_jurisdiction,
    list_supported_countries
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

VECTOR_FILE = os.path.join(
    MODEL_DIR,
    "patent_tfidf_vectorizer.pkl"
)

MATRIX_FILE = os.path.join(
    MODEL_DIR,
    "patent_tfidf_matrix.pkl"
)

DATABASE_FILE = os.path.join(
    MODEL_DIR,
    "patent_database.pkl"
)

MODEL_NAME = "TF-IDF + Multi-Signal Prior-Art Ranking"

MAX_RESULTS = 20
MIN_INPUT_WORDS = 10


# ============================================================
# FASTAPI
# ============================================================

app = FastAPI(
    title="PatentAI - Patent Prior-Art Analysis System",
    description=(
        "NLP-based patent prior-art analysis using "
        "TF-IDF, cosine similarity and multi-signal "
        "technical relevance ranking."
    ),
    version="3.0.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ============================================================
# SERVE GENERATED PDF REPORTS
#
# The frontend downloads PDFs from API_URL + "/reports/<file>".
# This makes the "reports" folder that generate-report and
# research-report write into actually reachable over HTTP.
# ============================================================

REPORTS_DIR = os.path.join(BASE_DIR, "reports")

os.makedirs(REPORTS_DIR, exist_ok=True)

app.mount(
    "/reports",
    StaticFiles(directory=REPORTS_DIR),
    name="reports"
)


# ============================================================
# REQUEST MODELS
# ============================================================

class PatentRequest(BaseModel):

    text: str = Field(
        ...,
        min_length=1,
        description="Patent idea, invention description or patent text"
    )

    top_n: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of prior-art results"
    )

    proceed_to_file: Optional[bool] = Field(
        default=None,
        description=(
            "Whether the user has decided to proceed toward filing "
            "this idea. None = not yet decided (specification is still "
            "included as a preview). True = include the full draft "
            "specification in the PDF. False = leave out the "
            "specification and produce a research-only summary."
        )
    )

    specification_override: Optional[dict] = Field(
        default=None,
        description=(
            "User-edited specification fields. If provided, these "
            "values replace the AI-generated draft for the fields "
            "given (title, field_of_invention, background, summary, "
            "detailed_description, claims [list of strings], "
            "abstract) before the PDF is generated. Any field left "
            "out keeps the AI-generated version."
        )
    )

    country: Optional[str] = Field(
        default="GENERIC",
        description=(
            "Country/jurisdiction filter for patent filing guidance. "
            "Accepts 'IN' (India), 'US' (USA), 'GB' (UK), or "
            "'GENERIC'/'AUTO' (default) to auto-detect the intended "
            "filing country from the idea text, falling back to "
            "jurisdiction-neutral guidance if nothing is detected."
        )
    )


# ============================================================
# GLOBAL MODEL VARIABLES
# ============================================================

vectorizer = None
patent_matrix = None
patent_data = None

dataset_text_column = None


# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text(text):

    if text is None:
        return ""

    text = str(text)

    text = text.lower()

    text = re.sub(
        r"https?://\S+|www\.\S+",
        " ",
        text
    )

    text = re.sub(
        r"[^a-zA-Z0-9\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# STOPWORDS
# ============================================================

STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "from",
    "that",
    "this",
    "using",
    "use",
    "used",
    "method",
    "system",
    "device",
    "based",
    "into",
    "such",
    "are",
    "was",
    "were",
    "has",
    "have",
    "having",
    "which",
    "where",
    "when",
    "than",
    "then",
    "also",
    "can",
    "may",
    "its",
    "their",
    "there",
    "through",
    "one",
    "two",
    "provides",
    "provided",
    "configured",
    "includes",
    "including",
    "comprises",
    "comprising",
    "apparatus",
    "invention",
    "present",
    "according",
    "application",
    "applications"
}


# ============================================================
# TECHNOLOGY DICTIONARY
# ============================================================

TECHNOLOGY_KEYWORDS = {

    "Artificial Intelligence": [
        "artificial intelligence",
        " ai ",
        "intelligent system",
        "intelligent systems"
    ],

    "Machine Learning": [
        "machine learning",
        " ml ",
        "learning algorithm",
        "learning model",
        "trained model",
        "training model"
    ],

    "Deep Learning": [
        "deep learning",
        "deep neural",
        "convolutional neural",
        "cnn",
        "convolution neural"
    ],

    "Computer Vision": [
        "computer vision",
        "image recognition",
        "visual recognition",
        "object detection",
        "image classification",
        "visual analysis"
    ],

    "Image Processing": [
        "image processing",
        "image analysis",
        "digital image",
        "image enhancement",
        "image segmentation",
        "image feature"
    ],

    "Natural Language Processing": [
        "natural language processing",
        " nlp ",
        "text processing",
        "language model"
    ],

    "Internet of Things": [
        "internet of things",
        "iot",
        "connected device",
        "smart sensor"
    ],

    "Blockchain": [
        "blockchain",
        "distributed ledger",
        "smart contract"
    ],

    "Cloud Computing": [
        "cloud computing",
        "cloud platform",
        "cloud server",
        "cloud based"
    ],

    "Robotics": [
        "robot",
        "robotic",
        "robotics",
        "autonomous robot"
    ],

    "Sensor Technology": [
        "sensor",
        "sensors",
        "sensor based",
        "sensor data"
    ],

    "Data Analytics": [
        "data analytics",
        "data analysis",
        "predictive analytics",
        "data processing"
    ],

    "Cybersecurity": [
        "cybersecurity",
        "cyber security",
        "encryption",
        "authentication",
        "intrusion detection",
        "access control"
    ],

    "Wireless Communication": [
        "wireless communication",
        "wireless network",
        "5g",
        "4g",
        "wi fi",
        "wifi"
    ],

    "Mobile Technology": [
        "mobile application",
        "mobile device",
        "smartphone",
        "mobile platform"
    ]
}


# ============================================================
# DOMAIN DICTIONARY
# IMPORTANT:
# Order matters. Specific domains are checked first.
# ============================================================

DOMAIN_KEYWORDS = {

    "Agriculture": [
        "agriculture",
        "agricultural",
        "crop",
        "crops",
        "farming",
        "farmer",
        "farm",
        "plant disease",
        "crop disease",
        "soil",
        "irrigation",
        "cultivation",
        "harvest",
        "pesticide",
        "fertilizer"
    ],

    "Healthcare": [
        "healthcare",
        "hospital",
        "medical",
        "medicine",
        "patient",
        "clinical",
        "diagnosis",
        "diagnostic",
        "doctor",
        "therapy",
        "treatment",
        "health monitoring"
    ],

    "Automotive": [
        "automotive",
        "vehicle",
        "vehicles",
        "car",
        "cars",
        "automobile",
        "driving",
        "driver",
        "engine",
        "braking"
    ],

    "Finance": [
        "finance",
        "financial",
        "banking",
        "bank",
        "payment",
        "transaction",
        "credit",
        "loan",
        "insurance"
    ],

    "Education": [
        "education",
        "student",
        "students",
        "school",
        "university",
        "teaching",
        "teacher",
        "learning management",
        "e learning",
        "tutoring"
    ],

    "Telecommunications": [
        "telecommunication",
        "telecommunications",
        "wireless communication",
        "cellular",
        "5g",
        "4g",
        "network communication",
        "radio communication"
    ],

    "Energy": [
        "energy",
        "solar",
        "electricity",
        "battery",
        "power generation",
        "power system",
        "renewable energy",
        "wind energy"
    ],

    "Manufacturing": [
        "manufacturing",
        "factory",
        "industrial",
        "production line",
        "assembly",
        "machining",
        "manufacturing process"
    ],

    "Security": [
        "cybersecurity",
        "cyber security",
        "encryption",
        "authentication",
        "security system",
        "intrusion detection",
        "access control"
    ],

    "Environment": [
        "environment",
        "pollution",
        "climate",
        "waste management",
        "water pollution",
        "air pollution"
    ],

    "Transportation": [
        "transportation",
        "traffic",
        "logistics",
        "road traffic",
        "public transport",
        "vehicle routing"
    ]
}


# ============================================================
# IPC FALLBACK
# ============================================================

IPC_DOMAIN_MAP = {

    "A01": "Agriculture",
    "A61B": "Healthcare",
    "A61": "Healthcare",

    "B60": "Automotive",
    "B62": "Automotive",

    "G06Q": "Finance",
    "G09B": "Education",

    "H04W": "Telecommunications",
    "H04": "Telecommunications",

    "H01M": "Energy",
    "F03": "Energy",

    "B23": "Manufacturing",
    "B25": "Manufacturing",

    "G06F": "Computer Science",
    "G06N": "Computer Science",

    "G08G": "Transportation",
    "B61": "Transportation"
}


# ============================================================
# FIND COLUMN
# ============================================================

def find_column(df, keywords):

    normalized = {}

    for column in df.columns:

        name = str(column).strip().lower()

        name = name.replace("_", " ")

        name = re.sub(
            r"\s+",
            " ",
            name
        )

        normalized[name] = column

    for keyword in keywords:

        keyword_normalized = (
            keyword.lower()
            .replace("_", " ")
        )

        if keyword_normalized in normalized:

            return normalized[
                keyword_normalized
            ]

    for column in df.columns:

        name = str(column).lower()

        for keyword in keywords:

            if keyword.lower() in name:

                return column

    return None


# ============================================================
# GET DATABASE COLUMN
# ============================================================

def get_database_column(keywords):

    if patent_data is None:
        return None

    return find_column(
        patent_data,
        keywords
    )


# ============================================================
# GET PATENT TITLE
# ============================================================

def get_patent_title(row):

    for key in [
        "Title",
        "title",
        "Patent Title",
        "patent_title",
        "Invention Title"
    ]:

        if key in row.index:

            value = row.get(key)

            if pd.notna(value):

                value = str(value).strip()

                if value and value.lower() not in {
                    "nan",
                    "none",
                    "untitled"
                }:

                    return value

    return "Untitled Patent"


# ============================================================
# GET PATENT FIELD
# ============================================================

def get_patent_field(row):

    for key in [
        "Field Of Invention",
        "Field of Invention",
        "field",
        "Technology Field"
    ]:

        if key in row.index:

            value = row.get(key)

            if pd.notna(value):

                value = str(value).strip()

                if value and value.lower() not in {
                    "nan",
                    "none",
                    "not specified"
                }:

                    return value

    return "Not specified"


# ============================================================
# GET IPC
# ============================================================

def get_patent_ipc(row):

    for key in [
        "Classification (IPC)",
        "IPC",
        "IPC Classification",
        "ipc"
    ]:

        if key in row.index:

            value = row.get(key)

            if pd.notna(value):

                value = str(value).strip()

                if value and value.lower() not in {
                    "nan",
                    "none"
                }:

                    return value

    return "Classification unavailable"


# ============================================================
# TECHNOLOGY DETECTION
# ============================================================

def extract_technologies(text):

    text_lower = " " + clean_text(text) + " "

    detected = []

    for technology, keywords in TECHNOLOGY_KEYWORDS.items():

        for keyword in keywords:

            if keyword in text_lower:

                detected.append(
                    technology
                )

                break

    return detected


# ============================================================
# DOMAIN DETECTION
# ============================================================

def extract_domain_scores(text):

    text_lower = " " + clean_text(text) + " "

    scores = {}

    for domain, keywords in DOMAIN_KEYWORDS.items():

        score = 0

        for keyword in keywords:

            keyword_clean = clean_text(keyword)

            if not keyword_clean:
                continue

            occurrences = text_lower.count(
                " " + keyword_clean + " "
            )

            if occurrences > 0:

                # Multi-word technical phrases are stronger.
                weight = (
                    3
                    if len(keyword_clean.split()) >= 2
                    else 1
                )

                score += occurrences * weight

        scores[domain] = score

    return scores


def extract_domains(text):

    scores = extract_domain_scores(
        text
    )

    positive = [
        (domain, score)
        for domain, score in scores.items()
        if score > 0
    ]

    positive.sort(
        key=lambda x: x[1],
        reverse=True
    )

    return [
        domain
        for domain, score in positive[:3]
    ]


def get_primary_domain(text):

    scores = extract_domain_scores(
        text
    )

    positive = [
        (domain, score)
        for domain, score in scores.items()
        if score > 0
    ]

    if not positive:
        return None

    positive.sort(
        key=lambda x: x[1],
        reverse=True
    )

    return positive[0][0]


# ============================================================
# KEY CONCEPT EXTRACTION
# ============================================================

def extract_keywords(
    text,
    max_keywords=10
):

    cleaned = clean_text(
        text
    )

    if not cleaned:
        return []

    words = cleaned.split()

    frequency = {}

    for word in words:

        if (
            len(word) < 3
            or word in STOPWORDS
            or word.isdigit()
        ):
            continue

        frequency[word] = (
            frequency.get(
                word,
                0
            ) + 1
        )

    sorted_words = sorted(
        frequency.items(),
        key=lambda x: (
            x[1],
            len(x[0])
        ),
        reverse=True
    )

    return [
        word
        for word, count in sorted_words[
            :max_keywords
        ]
    ]


# ============================================================
# TECHNICAL CONCEPT PHRASES
# ============================================================

TECHNICAL_PHRASES = [

    "crop disease detection",
    "plant disease detection",
    "disease detection",
    "image processing",
    "image classification",
    "image recognition",
    "computer vision",
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "disease classification",
    "crop monitoring",
    "health monitoring",
    "object detection",
    "feature extraction",
    "pattern recognition",
    "predictive analysis",
    "data analysis",
    "digital application",
    "mobile application",
    "remote monitoring",
    "sensor based system"
]


def extract_concepts(text):

    text_lower = clean_text(
        text
    )

    concepts = []

    for phrase in TECHNICAL_PHRASES:

        if phrase in text_lower:

            concepts.append(
                phrase
            )

    return concepts


# ============================================================
# GENERATED TITLE
# ============================================================

def generate_patent_title(text):

    cleaned = clean_text(
        text
    )

    domains = extract_domains(
        cleaned
    )

    technologies = extract_technologies(
        cleaned
    )

    concepts = extract_concepts(
        cleaned
    )

    # Highly specific known combination
    if (
        "Agriculture" in domains
        and (
            "Machine Learning" in technologies
            or "Artificial Intelligence" in technologies
        )
        and (
            "Computer Vision" in technologies
            or "Image Processing" in technologies
        )
        and "crop disease detection" in concepts
    ):

        return (
            "Machine Learning Based Crop Disease "
            "Detection Using Image Processing"
        )

    if (
        "Agriculture" in domains
        and "crop disease detection" in concepts
    ):

        return (
            "Image Based Crop Disease Detection System"
        )

    if (
        "Machine Learning" in technologies
        and "Computer Vision" in technologies
    ):

        domain = (
            domains[0]
            if domains
            else "Technical"
        )

        return (
            "Machine Learning Based "
            + domain
            + " Image Analysis System"
        )

    if technologies and domains:

        return (
            technologies[0]
            + " Based "
            + domains[0]
            + " System"
        )

    if technologies:

        return (
            technologies[0]
            + " Based Intelligent System"
        )

    if domains:

        return (
            domains[0]
            + " Technology System"
        )

    keywords = extract_keywords(
        cleaned,
        5
    )

    if keywords:

        return (
            " ".join(
                word.title()
                for word in keywords
            )
            + " Technology"
        )

    return "Patent Analysis Result"


# ============================================================
# IPC DOMAIN
# ============================================================

def infer_domain_from_ipc(ipc):

    if not ipc:
        return None

    value = (
        str(ipc)
        .upper()
        .replace(" ", "")
    )

    for prefix in sorted(
        IPC_DOMAIN_MAP.keys(),
        key=len,
        reverse=True
    ):

        if value.startswith(prefix):

            return IPC_DOMAIN_MAP[
                prefix
            ]

    return None


# ============================================================
# PATENT CONTEXT
# ============================================================

def get_patent_context(row):

    pieces = []

    for key in [
        "Title",
        "Field Of Invention",
        "Classification (IPC)"
    ]:

        if key in row.index:

            value = row.get(key)

            if pd.notna(value):

                value = str(value).strip()

                if value:

                    pieces.append(
                        value
                    )

    if not pieces:

        return "Patent context unavailable."

    return " | ".join(
        pieces
    )


# ============================================================
# DOMAIN MATCH
# ============================================================

def calculate_domain_match(
    query_domains,
    patent_domains
):

    if not query_domains or not patent_domains:

        return 0.0

    query_set = set(
        query_domains
    )

    patent_set = set(
        patent_domains
    )

    intersection = (
        query_set
        & patent_set
    )

    if not intersection:
        return 0.0

    return (
        len(intersection)
        / len(query_set)
    ) * 100


# ============================================================
# TECHNOLOGY MATCH
# ============================================================

def calculate_technology_match(
    query_technologies,
    patent_technologies
):

    if (
        not query_technologies
        or not patent_technologies
    ):

        return 0.0

    query_set = set(
        query_technologies
    )

    patent_set = set(
        patent_technologies
    )

    intersection = (
        query_set
        & patent_set
    )

    return (
        len(intersection)
        / len(query_set)
    ) * 100


# ============================================================
# CONCEPT MATCH
# ============================================================

def calculate_concept_match(
    query_concepts,
    patent_text
):

    if not query_concepts:

        return 0.0

    patent_clean = clean_text(
        patent_text
    )

    matches = 0

    for concept in query_concepts:

        if clean_text(concept) in patent_clean:

            matches += 1

    return (
        matches
        / len(query_concepts)
    ) * 100


# ============================================================
# RELEVANCE SCORE
# ============================================================

def calculate_relevance_score(
    cosine_score,
    technology_score,
    domain_score,
    concept_score
):

    # Main NLP similarity signal
    text_weight = 0.45

    # Technical similarity
    technology_weight = 0.20

    # Application domain
    domain_weight = 0.20

    # Explicit technical phrases
    concept_weight = 0.15

    score = (

        cosine_score
        * text_weight

        +

        technology_score
        * technology_weight

        +

        domain_score
        * domain_weight

        +

        concept_score
        * concept_weight
    )

    return round(
        score,
        2
    )


# ============================================================
# RELEVANCE LABEL
# ============================================================

def relevance_label(score):

    if score >= 70:

        return "Highly Relevant"

    if score >= 50:

        return "Relevant"

    if score >= 30:

        return "Moderately Relevant"

    if score >= 15:

        return "Low Relevance"

    return "Very Low Relevance"


# ============================================================
# SIMILARITY LABEL
# ============================================================

def similarity_label(score):

    if score >= 80:

        return "Very High Similarity"

    if score >= 60:

        return "High Similarity"

    if score >= 40:

        return "Moderate Similarity"

    if score >= 20:

        return "Low Similarity"

    return "Very Low Similarity"


# ============================================================
# INPUT QUALITY
# ============================================================

def assess_input_quality(text):

    cleaned = clean_text(
        text
    )

    words = cleaned.split()

    if len(words) < MIN_INPUT_WORDS:

        return (
            "Please provide a more detailed invention "
            "description. Include the technical problem, "
            "solution, components, process and application "
            "domain."
        )

    if vectorizer is not None:

        try:

            vector = vectorizer.transform(
                [cleaned]
            )

            if vector.nnz == 0:

                return (
                    "The supplied text does not contain "
                    "terms recognized by the trained patent "
                    "vocabulary. Please provide more "
                    "technical details."
                )

        except Exception:
            pass

    return None


# ============================================================
# LOAD MODELS
# ============================================================

def load_models():

    global vectorizer
    global patent_matrix
    global patent_data

    print()
    print("=" * 60)
    print("LOADING TRAINED PATENT NLP MODELS")
    print("=" * 60)

    # --------------------------------------------------------
    # Vectorizer
    # --------------------------------------------------------

    if not os.path.exists(
        VECTOR_FILE
    ):

        print(
            "[ERROR] Vectorizer not found:"
        )

        print(
            VECTOR_FILE
        )

        return

    try:

        vectorizer = joblib.load(
            VECTOR_FILE
        )

        print(
            "[SUCCESS] Vectorizer loaded:",
            VECTOR_FILE
        )

    except Exception as error:

        print(
            "[ERROR] Vectorizer loading failed:",
            error
        )

        vectorizer = None

    # --------------------------------------------------------
    # Matrix
    # --------------------------------------------------------

    if not os.path.exists(
        MATRIX_FILE
    ):

        print(
            "[ERROR] TF-IDF matrix not found:"
        )

        print(
            MATRIX_FILE
        )

        return

    try:

        patent_matrix = joblib.load(
            MATRIX_FILE
        )

        print(
            "[SUCCESS] TF-IDF matrix loaded:",
            MATRIX_FILE
        )

    except Exception as error:

        print(
            "[ERROR] Matrix loading failed:",
            error
        )

        patent_matrix = None

    # --------------------------------------------------------
    # Database
    # --------------------------------------------------------

    if not os.path.exists(
        DATABASE_FILE
    ):

        print(
            "[ERROR] Patent database not found:"
        )

        print(
            DATABASE_FILE
        )

        return

    try:

        patent_data = joblib.load(
            DATABASE_FILE
        )

        print(
            "[SUCCESS] Patent database loaded:",
            DATABASE_FILE
        )

    except Exception as error:

        print(
            "[ERROR] Database loading failed:",
            error
        )

        patent_data = None

    print()
    print("=" * 60)
    print("MODEL STATUS")
    print("=" * 60)

    print(
        "Vectorizer loaded :",
        vectorizer is not None
    )

    print(
        "Matrix loaded     :",
        patent_matrix is not None
    )

    print(
        "Database loaded   :",
        patent_data is not None
    )

    if patent_data is not None:

        print(
            "Database patents :",
            len(patent_data)
        )

    if patent_matrix is not None:

        print(
            "Matrix rows       :",
            patent_matrix.shape[0]
        )

    if vectorizer is not None:

        try:

            print(
                "TF-IDF features   :",
                len(
                    vectorizer.get_feature_names_out()
                )
            )

        except Exception:
            pass

    if patent_data is not None:

        print(
            "Database columns  :",
            len(patent_data.columns)
        )

    if (
        patent_matrix is not None
        and patent_data is not None
        and patent_matrix.shape[0]
        == len(patent_data)
    ):

        print()
        print(
            "[SUCCESS] TF-IDF matrix and patent database are aligned."
        )

    print("=" * 60)


# ============================================================
# BUILD PATENT TEXT
# ============================================================

def get_searchable_text(row):

    fields = []

    # IMPORTANT:
    # Your database has Title + Field Of Invention.
    # We include classification because it contains
    # useful technical information.

    for key in [
        "Title",
        "Field Of Invention",
        "Classification (IPC)"
    ]:

        if key in row.index:

            value = row.get(key)

            if pd.notna(value):

                value = str(
                    value
                ).strip()

                if value:

                    fields.append(
                        value
                    )

    return " ".join(
        fields
    )


# ============================================================
# PATENT TECHNOLOGY / DOMAIN
# ============================================================

def analyze_existing_patent(row):

    text = get_searchable_text(
        row
    )

    technologies = extract_technologies(
        text
    )

    domains = extract_domains(
        text
    )

    ipc = get_patent_ipc(
        row
    )

    if not domains:

        ipc_domain = infer_domain_from_ipc(
            ipc
        )

        if ipc_domain:

            domains = [
                ipc_domain
            ]

    concepts = extract_concepts(
        text
    )

    return {
        "text": text,
        "technologies": technologies,
        "domains": domains,
        "concepts": concepts
    }


# ============================================================
# FIND SIMILAR PATENTS
# ============================================================

def find_similar_patents(
    query_text,
    top_n
):

    if vectorizer is None:

        raise HTTPException(
            status_code=500,
            detail="TF-IDF vectorizer is not loaded."
        )

    if patent_matrix is None:

        raise HTTPException(
            status_code=500,
            detail="TF-IDF matrix is not loaded."
        )

    if patent_data is None:

        raise HTTPException(
            status_code=500,
            detail="Patent database is not loaded."
        )

    cleaned_query = clean_text(
        query_text
    )

    query_vector = vectorizer.transform(
        [cleaned_query]
    )

    similarities = cosine_similarity(
        query_vector,
        patent_matrix
    )[0]

    # --------------------------------------------------------
    # Query understanding
    # --------------------------------------------------------

    query_domains = extract_domains(
        query_text
    )

    query_technologies = extract_technologies(
        query_text
    )

    query_concepts = extract_concepts(
        query_text
    )

    # --------------------------------------------------------
    # First retrieve more candidates
    #
    # We don't immediately take top_n because a generic
    # TF-IDF result may outrank a more technically relevant
    # patent.
    # --------------------------------------------------------

    candidate_count = min(
        max(top_n * 10, 100),
        len(similarities)
    )

    candidate_indices = np.argsort(
        similarities
    )[::-1][
        :candidate_count
    ]

    scored_results = []

    for index in candidate_indices:

        row = patent_data.iloc[
            index
        ]

        cosine_score = (
            float(
                similarities[index]
            ) * 100
        )

        patent_info = analyze_existing_patent(
            row
        )

        technology_score = calculate_technology_match(
            query_technologies,
            patent_info["technologies"]
        )

        domain_score = calculate_domain_match(
            query_domains,
            patent_info["domains"]
        )

        concept_score = calculate_concept_match(
            query_concepts,
            patent_info["text"]
        )

        relevance_score = calculate_relevance_score(
            cosine_score,
            technology_score,
            domain_score,
            concept_score
        )

        scored_results.append({

            "index":
                int(index),

            "cosine_similarity":
                round(
                    cosine_score,
                    2
                ),

            "technology_match":
                round(
                    technology_score,
                    2
                ),

            "domain_match":
                round(
                    domain_score,
                    2
                ),

            "concept_overlap":
                round(
                    concept_score,
                    2
                ),

            "relevance_score":
                relevance_score,

            "row":
                row,

            "patent_info":
                patent_info
        })

    # --------------------------------------------------------
    # Final ranking
    # --------------------------------------------------------

    scored_results.sort(
        key=lambda x: (
            x["relevance_score"],
            x["cosine_similarity"]
        ),
        reverse=True
    )

    results = []

    for item in scored_results[
        :top_n
    ]:

        row = item["row"]

        patent_info = item[
            "patent_info"
        ]

        relevance = item[
            "relevance_score"
        ]

        results.append({

            "rank":
                len(results) + 1,

            "title":
                get_patent_title(row),

            "field":
                get_patent_field(row),

            "ipc":
                get_patent_ipc(row),

            "context":
                get_patent_context(row),

            "technologies":
                patent_info[
                    "technologies"
                ],

            "domains":
                patent_info[
                    "domains"
                ],

            "overlapping_concepts":
                patent_info[
                    "concepts"
                ],

            "similarity":
                item[
                    "cosine_similarity"
                ],

            "similarity_label":
                similarity_label(
                    item[
                        "cosine_similarity"
                    ]
                ),

            "technology_match":
                item[
                    "technology_match"
                ],

            "domain_match":
                item[
                    "domain_match"
                ],

            "concept_overlap":
                item[
                    "concept_overlap"
                ],

            "relevance_score":
                relevance,

            "relevance_label":
                relevance_label(
                    relevance
                )
        })

    return results


# ============================================================
# PATENT UNDERSTANDING
# ============================================================

def analyze_patent_understanding(
    text
):

    domains = extract_domains(
        text
    )

    technologies = extract_technologies(
        text
    )

    keywords = extract_keywords(
        text
    )

    concepts = extract_concepts(
        text
    )

    primary_domain = get_primary_domain(
        text
    )

    # --------------------------------------------------------
    # Technical field
    # --------------------------------------------------------

    field_parts = []

    if primary_domain:

        field_parts.append(
            primary_domain
        )

    for technology in technologies:

        if len(field_parts) >= 3:
            break

        if technology not in field_parts:

            field_parts.append(
                technology
            )

    technical_field = (
        " / ".join(field_parts)
        if field_parts
        else "Technology / Engineering"
    )

    return {

        "generated_title":
            generate_patent_title(
                text
            ),

        "technical_field":
            technical_field,

        "primary_domain":
            primary_domain
            if primary_domain
            else "Not detected",

        "domains":
            domains,

        "technologies":
            technologies,

        "keywords":
            keywords,

        "technical_concepts":
            concepts,

        "summary":
            generate_understanding_summary(
                primary_domain,
                technologies,
                concepts
            )
    }


# ============================================================
# UNDERSTANDING SUMMARY
# ============================================================

def generate_understanding_summary(
    primary_domain,
    technologies,
    concepts
):

    domain_text = (
        primary_domain
        if primary_domain
        else "a technical domain"
    )

    if technologies:

        technology_text = ", ".join(
            technologies[:4]
        )

    else:

        technology_text = (
            "technical processing methods"
        )

    if concepts:

        concept_text = ", ".join(
            concepts[:4]
        )

        return (
            "The submitted invention is primarily "
            "associated with "
            + domain_text
            + " and uses "
            + technology_text
            + ". Key technical concepts identified "
            "include "
            + concept_text
            + "."
        )

    return (
        "The submitted invention is primarily "
        "associated with "
        + domain_text
        + " and uses "
        + technology_text
        + "."
    )


# ============================================================
# RESEARCH REVIEW
# ============================================================

def build_research_review(
    query_information,
    results
):

    if not results:

        return {

            "overall_assessment":
                "No prior-art records were retrieved.",

            "existing_work":
                "No sufficiently similar records were found.",

            "major_overlap":
                [],

            "research_recommendation":
                "Expand the search using additional technical terminology.",

            "highest_relevance":
                0,

            "highest_similarity":
                0,

            "highest_relevance_patent":
                None,

            "highest_similarity_patent":
                None
        }

    top_result = results[0]

    highest_relevance = top_result[
        "relevance_score"
    ]

    highest_similarity = max(
        result["similarity"]
        for result in results
    )

    highest_similarity_result = max(
        results,
        key=lambda x: x["similarity"]
    )

    # --------------------------------------------------------
    # Overall assessment
    # --------------------------------------------------------

    if highest_relevance >= 70:

        assessment = (
            "The retrieved prior-art records contain "
            "strong technical and/or domain-level "
            "similarity with the submitted invention. "
            "The highest-ranked records should be "
            "reviewed carefully for overlapping features "
            "and claims."
        )

    elif highest_relevance >= 50:

        assessment = (
            "The retrieved records show meaningful "
            "technical similarity with the submitted "
            "invention. Detailed comparison of the "
            "technical implementation and claims is "
            "recommended."
        )

    elif highest_relevance >= 30:

        assessment = (
            "The retrieved records show moderate "
            "technical relevance. Some concepts overlap, "
            "but further searching with more specific "
            "terminology is recommended."
        )

    else:

        assessment = (
            "The retrieved records show limited overall "
            "relevance. Although some technical concepts "
            "overlap, broader and more detailed prior-art "
            "searching is recommended."
        )

    # --------------------------------------------------------
    # Existing technologies
    # --------------------------------------------------------

    technologies = set()

    for result in results:

        for technology in result[
            "technologies"
        ]:

            technologies.add(
                technology
            )

    existing_work = (
        "Retrieved prior art contains related technologies "
        "including "
        + ", ".join(
            sorted(
                technologies
            )
        )
        + "."
        if technologies
        else
        "The retrieved prior art contains technically related records."
    )

    # --------------------------------------------------------
    # Overlap
    # --------------------------------------------------------

    overlap = []

    query_domains = query_information[
        "domains"
    ]

    query_technologies = query_information[
        "technologies"
    ]

    query_concepts = query_information[
        "technical_concepts"
    ]

    if query_domains:

        overlap.append(
            "Domains: "
            + ", ".join(
                query_domains
            )
        )

    if query_technologies:

        overlap.append(
            "Technologies: "
            + ", ".join(
                query_technologies
            )
        )

    if query_concepts:

        common_concepts = set()

        for result in results:

            common_concepts.update(
                set(
                    result[
                        "overlapping_concepts"
                    ]
                )
            )

        if common_concepts:

            overlap.append(
                "Technical concepts: "
                + ", ".join(
                    sorted(
                        common_concepts
                    )[:10]
                )
            )

    # --------------------------------------------------------
    # Recommendation
    # --------------------------------------------------------

    recommendation = (
        "Review the highest-ranked prior-art records "
        "individually. Compare the proposed invention "
        "against each record with particular attention "
        "to the technical problem, components, processing "
        "steps, algorithms, system architecture, input "
        "and output mechanisms, and claims. "
    )

    if highest_relevance < 50:

        recommendation += (
            "Because the overall relevance is not high, "
            "expand the search using alternative technical "
            "terminology, synonyms and more specific "
            "feature descriptions."
        )

    else:

        recommendation += (
            "The records with high relevance should receive "
            "priority during detailed prior-art review."
        )

    return {

        "overall_assessment":
            assessment,

        "existing_work":
            existing_work,

        "major_overlap":
            overlap,

        "research_recommendation":
            recommendation,

        "highest_relevance":
            highest_relevance,

        "highest_similarity":
            highest_similarity,

        "highest_relevance_patent":
            top_result[
                "title"
            ],

        "highest_similarity_patent":
            highest_similarity_result[
                "title"
            ]
    }


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {

        "status":
            "success",

        "message":
            "PatentAI Patent Prior-Art Analysis API is running.",

        "model":
            MODEL_NAME,

        "version":
            "3.0",

        "endpoints": [
            "/analyze",
            "/model-info",
            "/generate-report",
            "/docs"
        ]
    }


# ============================================================
# MODEL INFO
# ============================================================

@app.get("/model-info")
def model_info():

    features = 0

    if vectorizer is not None:

        try:

            features = len(
                vectorizer.get_feature_names_out()
            )

        except Exception:
            features = 0

    return {

        "status":
            "success",

        "model":
            MODEL_NAME,

        "total_patents":
            len(patent_data)
            if patent_data is not None
            else 0,

        "features":
            features,

        "vectorizer_loaded":
            vectorizer is not None,

        "matrix_loaded":
            patent_matrix is not None,

        "database_loaded":
            patent_data is not None,

        "similarity_method":
            "Cosine Similarity",

        "ranking_method":
            (
                "45% Text Similarity + "
                "20% Technology Match + "
                "20% Domain Match + "
                "15% Concept Overlap"
            ),

        "database_columns":
            list(
                patent_data.columns
            )
            if patent_data is not None
            else []
    }


# ============================================================
# ANALYZE
# ============================================================

@app.get("/countries")
def get_supported_countries():
    """
    Returns the list of country/jurisdiction filters the frontend
    can offer (e.g. India / USA / UK), used to populate the
    'Filing country' dropdown.
    """

    return {
        "success": True,
        "countries": list_supported_countries()
    }


@app.get("/jurisdiction/{country_code}")
def get_jurisdiction_flow(country_code: str):
    """
    Returns the full filing flow (office, forms/steps, fees,
    timeline, software-patentability note) for a given country
    code (IN / US / GB / GENERIC), with NO invention text needed.

    This powers the live 'Filing Process Flow' preview panel on
    the frontend: the moment a client picks a country from the
    dropdown, the app calls this endpoint and re-renders the
    step-by-step flow instantly - so the country filter visibly
    changes the FLOW of the app, not just wording buried inside
    a generated PDF later on.
    """

    resolved_country = resolve_country(country_code, "")
    jurisdiction = get_jurisdiction(resolved_country)

    return {
        "success": True,
        "country": resolved_country,
        "jurisdiction": jurisdiction
    }


@app.post("/analyze")
def analyze_patent(
    request: PatentRequest
):

    text = request.text.strip()

    top_n = request.top_n

    if not text:

        raise HTTPException(
            status_code=400,
            detail="Please enter a patent description."
        )

    if len(text) > 500000:

        raise HTTPException(
            status_code=400,
            detail="Patent input is too large."
        )

    # --------------------------------------------------------
    # Input quality
    # --------------------------------------------------------

    quality_warning = assess_input_quality(
        text
    )

    if quality_warning:

        raise HTTPException(
            status_code=422,
            detail=quality_warning
        )

    try:

        # ----------------------------------------------------
        # Understand invention
        # ----------------------------------------------------

        understanding = (
            analyze_patent_understanding(
                text
            )
        )

        # ----------------------------------------------------
        # Prior art
        # ----------------------------------------------------

        results = find_similar_patents(
            text,
            top_n
        )

        # ----------------------------------------------------
        # Research review
        # ----------------------------------------------------

        research_review = build_research_review(
            understanding,
            results
        )

        # ----------------------------------------------------
        # Response
        # ----------------------------------------------------

        return {

            "success":
                True,

            "message":
                "Patent prior-art analysis completed successfully.",

            "query":
                text,

            "input_information":
                understanding,

            "patent_understanding":
                understanding,

            "prior_art_results":
                results,

            "results":
                results,

            "research_review":
                research_review,

            "total_results":
                len(results),

            "analysis_method": {

                "model":
                    MODEL_NAME,

                "vectorization":
                    "TF-IDF",

                "similarity":
                    "Cosine Similarity",

                "ranking":
                    (
                        "Weighted multi-signal relevance "
                        "ranking"
                    ),

                "ranking_weights": {

                    "text_similarity":
                        "45%",

                    "technology_match":
                        "20%",

                    "domain_match":
                        "20%",

                    "concept_overlap":
                        "15%"
                },

                "database":
                    "125687+ trained patent records"
            },

            "disclaimer":
                (
                    "Similarity and relevance scores are "
                    "research-support indicators based on "
                    "the available patent dataset. They do "
                    "not establish patent infringement, "
                    "novelty, validity, legal status or "
                    "patentability."
                )
        }

    except HTTPException:

        raise

    except Exception as error:

        print(
            "[ERROR] Patent analysis failed:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Patent analysis failed: "
                + str(error)
            )
        )


# ============================================================
# AI RESEARCHER ENDPOINT
#
# Takes a raw idea and, on top of the local /analyze pipeline,
# also fetches LIVE data from the internet:
#
#   - Live patents (Google Patents)
#   - Related research papers (Semantic Scholar)
#
# and turns everything into plain-English suggestions.
# ============================================================

def build_researcher_payload(request: PatentRequest):

    text = request.text.strip()
    top_n = request.top_n

    if not text:
        raise HTTPException(
            status_code=400,
            detail="Please enter a patent/invention idea."
        )

    quality_warning = assess_input_quality(text)

    if quality_warning:
        raise HTTPException(
            status_code=422,
            detail=quality_warning
        )

    # --------------------------------------------------------
    # 1) Understand the idea
    # --------------------------------------------------------

    understanding = analyze_patent_understanding(text)

    # --------------------------------------------------------
    # 2) Local prior art (offline TF-IDF dataset)
    # --------------------------------------------------------

    local_results = find_similar_patents(text, top_n)

    research_review = build_research_review(understanding, local_results)

    # --------------------------------------------------------
    # 3) Live web research
    # --------------------------------------------------------

    search_query = build_search_query(understanding)

    live_patents_result = fetch_live_patents(search_query, limit=top_n)
    papers_result = fetch_research_papers(search_query, limit=top_n)

    # --------------------------------------------------------
    # 4) Suggestions
    # --------------------------------------------------------

    suggestions = generate_idea_suggestions(
        understanding,
        local_results,
        live_patents_result,
        papers_result
    )

    # --------------------------------------------------------
    # 4b) LLM-powered analysis (Groq, llama-3.3-70b-versatile)
    #
    # If configured, this replaces the rule-based suggestions
    # with richer, idea-specific ones, and adds a step-by-step
    # guide for building THIS document plus a novelty
    # assessment. If not configured (no API key) or the call
    # fails, we silently keep the rule-based suggestions and a
    # generic fallback step-by-step guide - nothing breaks.
    # --------------------------------------------------------

    llm_result = generate_llm_analysis(
        text,
        understanding,
        local_results,
        live_patents_result["patents"],
        papers_result["papers"]
    )

    llm_powered = False
    novelty_assessment = None

    # --------------------------------------------------------
    # 4c) Resolve the country/jurisdiction filter
    #
    # Explicit selection (IN/US/GB) always wins; otherwise we
    # auto-detect the intended filing country from the idea
    # text itself, falling back to jurisdiction-neutral (GENERIC)
    # guidance.
    # --------------------------------------------------------

    resolved_country = resolve_country(request.country, text)
    jurisdiction_info = get_jurisdiction(resolved_country)

    if llm_result["error"] is None and llm_result["suggestions"]:
        suggestions = llm_result["suggestions"]
        build_steps = llm_result["build_steps"] or default_build_steps(
            understanding, resolved_country
        )
        novelty_assessment = llm_result["novelty_assessment"]
        llm_powered = True
    else:
        build_steps = default_build_steps(understanding, resolved_country)

    # --------------------------------------------------------
    # 5) Draft patent specification (title, background, claims...)
    # --------------------------------------------------------

    specification_draft = build_specification_draft(
        text,
        understanding,
        local_results,
        resolved_country
    )

    # --------------------------------------------------------
    # 5b) Apply user edits, if any, on top of the AI draft
    # --------------------------------------------------------

    editable_fields = [
        "title",
        "field_of_invention",
        "background",
        "summary",
        "detailed_description",
        "claims",
        "abstract"
    ]

    if request.specification_override:

        for field_name in editable_fields:

            override_value = request.specification_override.get(field_name)

            if override_value not in (None, "", []):
                specification_draft[field_name] = override_value

    return {
        "success": True,
        "message": "AI research completed successfully.",
        "query": text,
        "search_query": search_query,
        "idea_understanding": understanding,
        "local_prior_art": local_results,
        "research_review": research_review,
        "live_prior_art": live_patents_result["patents"],
        "live_prior_art_error": live_patents_result["error"],
        "related_research_papers": papers_result["papers"],
        "related_research_papers_error": papers_result["error"],
        "suggestions": suggestions,
        "build_steps": build_steps,
        "novelty_assessment": novelty_assessment,
        "llm_powered": llm_powered,
        "specification_draft": specification_draft,
        "proceed_to_file": request.proceed_to_file,
        "country": resolved_country,
        "jurisdiction_info": jurisdiction_info,
        "disclaimer": (
            "This report combines an offline patent-similarity model "
            "with best-effort live web results. It is a research aid, "
            "not legal advice, and does not establish patentability, "
            "novelty or freedom to operate."
        )
    }


@app.post("/research")
def research_idea(
    request: PatentRequest
):

    try:
        return build_researcher_payload(request)

    except HTTPException:
        raise

    except Exception as error:

        print("[ERROR] AI research failed:", error)

        raise HTTPException(
            status_code=500,
            detail="AI research failed: " + str(error)
        )


# ============================================================
# AI RESEARCHER PDF REPORT
#
# Runs the full researcher pipeline (local analysis + live
# patents + live papers + suggestions) and writes it to a PDF.
# ============================================================

@app.post("/research-report")
def research_report(
    request: PatentRequest
):

    try:
        payload = build_researcher_payload(request)

        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER
            from reportlab.platypus import (
                SimpleDocTemplate,
                Paragraph,
                Spacer,
                Table,
                TableStyle
            )

        except ImportError:
            raise HTTPException(
                status_code=500,
                detail="ReportLab is not installed. Run: pip install reportlab"
            )

        reports_dir = os.path.join(BASE_DIR, "reports")
        os.makedirs(reports_dir, exist_ok=True)

        filename = "ai_research_report.pdf"
        output_path = os.path.join(reports_dir, filename)

        styles = getSampleStyleSheet()
        title_style = styles["Title"]
        title_style.alignment = TA_CENTER
        heading_style = styles["Heading2"]
        body_style = styles["BodyText"]

        document = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )

        story = []

        story.append(Paragraph("PATENTAI", title_style))
        story.append(Paragraph("AI Idea Researcher Report", styles["Heading2"]))
        story.append(Spacer(1, 15))

        # ---------------- 1. Idea overview ----------------

        info = payload["idea_understanding"]

        story.append(Paragraph("1. IDEA OVERVIEW", heading_style))

        table_cell_style = ParagraphStyle(
            "ResearchTableCell",
            parent=body_style,
            fontName="Helvetica",
            fontSize=8.5,
            leading=10.5,
            spaceAfter=0,
            wordWrap="CJK"
        )
        table_label_style = ParagraphStyle(
            "ResearchTableLabel",
            parent=table_cell_style,
            fontName="Helvetica-Bold"
        )
        table_header_style = ParagraphStyle(
            "ResearchTableHeader",
            parent=table_cell_style,
            fontName="Helvetica-Bold",
            alignment=TA_CENTER
        )

        overview_data = [
            [Paragraph("Idea (as submitted)", table_label_style), Paragraph(xml_escape(str(payload.get("query", ""))[:2000]), table_cell_style)],
            [Paragraph("Generated Title", table_label_style), Paragraph(xml_escape(str(info.get("generated_title", ""))), table_cell_style)],
            [Paragraph("Technical Field", table_label_style), Paragraph(xml_escape(str(info.get("technical_field", ""))), table_cell_style)],
            [Paragraph("Primary Domain", table_label_style), Paragraph(xml_escape(str(info.get("primary_domain", ""))), table_cell_style)],
            [Paragraph("Technologies", table_label_style), Paragraph(xml_escape(", ".join(info.get("technologies", [])) or "Not detected"), table_cell_style)],
            [Paragraph("Search Terms Used", table_label_style), Paragraph(xml_escape(str(payload.get("search_query") or "Not available")), table_cell_style)],
        ]

        table = Table(overview_data, colWidths=[130, 350], hAlign="LEFT")
        table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(table)
        story.append(Spacer(1, 15))

        # ---------------- 2. Local prior art ----------------

        story.append(Paragraph("2. LOCAL PRIOR-ART RESULTS (offline dataset)", heading_style))

        local_data = [[
            Paragraph("Rank", table_header_style),
            Paragraph("Patent", table_header_style),
            Paragraph("Similarity", table_header_style),
            Paragraph("Relevance", table_header_style)
        ]]

        for result in payload["local_prior_art"]:
            local_data.append([
                Paragraph(str(result.get("rank", "")), table_cell_style),
                Paragraph(xml_escape(str(result.get("title", "Untitled Patent"))), table_cell_style),
                Paragraph(xml_escape(str(result.get("similarity", 0)) + "%"), table_cell_style),
                Paragraph(xml_escape(str(result.get("relevance_score", 0)) + "%"), table_cell_style)
            ])

        if len(local_data) == 1:
            local_data.append([
                Paragraph("-", table_cell_style),
                Paragraph("No local matches found.", table_cell_style),
                Paragraph("-", table_cell_style),
                Paragraph("-", table_cell_style)
            ])

        local_table = Table(local_data, colWidths=[40, 300, 75, 75], repeatRows=1, hAlign="LEFT")
        local_table.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ALIGN", (0, 1), (0, -1), "CENTER"),
            ("ALIGN", (2, 1), (3, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(local_table)
        story.append(Spacer(1, 15))

        # ---------------- 3. Live prior art ----------------

        story.append(Paragraph("3. LIVE PRIOR-ART RESULTS (fetched from the web)", heading_style))

        if payload["live_prior_art_error"]:
            story.append(Paragraph(
                "Live patent search unavailable: " + payload["live_prior_art_error"],
                body_style
            ))
        elif not payload["live_prior_art"]:
            story.append(Paragraph("No matching live patents found.", body_style))
        else:
            live_data = [[
                Paragraph("Patent Title", table_header_style),
                Paragraph("Publication No.", table_header_style),
                Paragraph("Filing Date", table_header_style)
            ]]
            for patent in payload["live_prior_art"]:
                live_data.append([
                    Paragraph(xml_escape(str(patent.get("title") or "")), table_cell_style),
                    Paragraph(xml_escape(str(patent.get("publication_number") or "-")), table_cell_style),
                    Paragraph(xml_escape(str(patent.get("filing_date") or patent.get("priority_date") or "-")), table_cell_style)
                ])

            live_table = Table(live_data, colWidths=[280, 120, 90], repeatRows=1, hAlign="LEFT")
            live_table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(live_table)

        story.append(Spacer(1, 15))

        # ---------------- 4. Related research papers ----------------

        story.append(Paragraph("4. AI SUGGESTIONS", heading_style))

        if payload.get("novelty_assessment"):
            story.append(Paragraph(
                "<b>Novelty assessment:</b> " + payload["novelty_assessment"],
                body_style
            ))
            story.append(Spacer(1, 8))

        for suggestion in payload["suggestions"]:
            story.append(Paragraph("• " + suggestion, body_style))
            story.append(Spacer(1, 6))

        if not payload.get("llm_powered"):
            story.append(Paragraph(
                "<i>Note: these are rule-based suggestions. Configure "
                "the Groq API key to enable richer, idea-specific AI "
                "suggestions.</i>",
                body_style
            ))

        story.append(Spacer(1, 10))

        # ---------------- 5. Suggested patent type ----------------

        story.append(Paragraph("5. SUGGESTED PATENT TYPE", heading_style))

        patent_type = payload["specification_draft"]["patent_type"]

        story.append(Paragraph("<b>" + patent_type["type"] + "</b>", body_style))
        story.append(Paragraph(patent_type["reason"], body_style))

        story.append(Spacer(1, 10))

        # ---------------- 5b. Jurisdiction & filing route ----------------

        jurisdiction = payload["jurisdiction_info"]

        story.append(Paragraph(
            "5B. FILING JURISDICTION: " + jurisdiction["country_name"].upper(),
            heading_style
        ))

        story.append(Paragraph(
            "<b>Patent office:</b> " + jurisdiction["patent_office"],
            body_style
        ))
        story.append(Paragraph(
            "<b>Governing law:</b> " + jurisdiction["governing_law"],
            body_style
        ))
        story.append(Spacer(1, 6))

        story.append(Paragraph("Filing route", styles["Heading3"]))
        for step_index, filing_step in enumerate(jurisdiction["filing_route"], start=1):
            story.append(Paragraph(str(step_index) + ". " + filing_step, body_style))
            story.append(Spacer(1, 4))

        story.append(Spacer(1, 6))
        story.append(Paragraph(
            "<b>Typical pendency:</b> " + jurisdiction["typical_pendency"],
            body_style
        ))
        story.append(Paragraph(
            "<b>Typical official fees:</b> " + jurisdiction["typical_official_fees"],
            body_style
        ))
        story.append(Paragraph(
            "<b>Novelty standard:</b> " + jurisdiction["local_novelty_note"],
            body_style
        ))
        story.append(Spacer(1, 10))

        # ---------------- 6. Related research papers ----------------

        story.append(Paragraph("6. RELATED RESEARCH PAPERS (fetched from the web)", heading_style))

        if payload["related_research_papers_error"]:
            story.append(Paragraph(
                "Related papers unavailable: " + payload["related_research_papers_error"],
                body_style
            ))
        elif not payload["related_research_papers"]:
            story.append(Paragraph("No closely related papers found.", body_style))
        else:
            for paper in payload["related_research_papers"]:
                authors = ", ".join(paper.get("authors", [])[:3]) or "Unknown authors"
                year = paper.get("year") or "n.d."
                story.append(Paragraph(
                    "<b>" + paper["title"] + "</b> (" + str(year) + ") - " + authors,
                    body_style
                ))
                story.append(Spacer(1, 6))

        story.append(Spacer(1, 10))

        # ---------------- 7. Step-by-step build guide ----------------

        story.append(Paragraph("7. STEP-BY-STEP: HOW TO BUILD THIS DOCUMENT", heading_style))

        for index, step in enumerate(payload.get("build_steps", []), start=1):
            story.append(Paragraph(
                "<b>" + str(index) + ". " + step.get("title", "") + "</b>",
                body_style
            ))
            story.append(Paragraph(step.get("description", ""), body_style))
            story.append(Spacer(1, 6))

        story.append(Spacer(1, 10))

        # ---------------- 8. Draft patent specification ----------------

        story.append(Paragraph("8. DRAFT PATENT SPECIFICATION", heading_style))

        spec = payload["specification_draft"]
        section_labels = jurisdiction["specification_terms"]

        story.append(Paragraph(
            "<i>Drafted as a " + section_labels["specification_full_name"] +
            " for filing in " + jurisdiction["country_name"] + ".</i>",
            body_style
        ))
        story.append(Spacer(1, 6))

        if payload.get("proceed_to_file") is False:

            story.append(Paragraph(
                "You indicated you do NOT want to proceed toward filing "
                "this idea right now, so the full draft specification "
                "and claims have been left out of this report. Only the "
                "suggested patent type is shown below for reference. "
                "You can re-run this report at any time and choose "
                "'Yes' to generate the full specification.",
                body_style
            ))
            story.append(Spacer(1, 8))

            story.append(Paragraph("Suggested Patent Type", styles["Heading3"]))
            story.append(Paragraph(
                spec["patent_type"]["type"] + " - " + spec["patent_type"]["reason"],
                body_style
            ))
            story.append(Spacer(1, 8))

        else:

            story.append(Paragraph("Title", styles["Heading3"]))
            story.append(Paragraph(spec["title"], body_style))
            story.append(Spacer(1, 8))

            story.append(Paragraph("Field of the Invention", styles["Heading3"]))
            story.append(Paragraph(spec["field_of_invention"], body_style))
            story.append(Spacer(1, 8))

            story.append(Paragraph("Background", styles["Heading3"]))
            story.append(Paragraph(spec["background"], body_style))
            story.append(Spacer(1, 8))

            story.append(Paragraph("Summary of the Invention", styles["Heading3"]))
            story.append(Paragraph(spec["summary"], body_style))
            story.append(Spacer(1, 8))

            story.append(Paragraph("Detailed Description", styles["Heading3"]))
            for paragraph in spec["detailed_description"].split("\n\n"):
                if paragraph.strip():
                    story.append(Paragraph(paragraph.strip(), body_style))
                    story.append(Spacer(1, 4))
            story.append(Spacer(1, 8))

            story.append(Paragraph(section_labels["claims_label"] + " (draft)", styles["Heading3"]))
            for claim in spec["claims"]:
                story.append(Paragraph(claim, body_style))
                story.append(Spacer(1, 4))
            story.append(Spacer(1, 8))

            story.append(Paragraph(section_labels["abstract_label"], styles["Heading3"]))
            story.append(Paragraph(spec["abstract"], body_style))
            story.append(Spacer(1, 8))

            story.append(Paragraph(
                "<i>" + spec["drafting_note"] + "</i>",
                body_style
            ))

        story.append(Spacer(1, 15))

        # ---------------- 7. Disclaimer ----------------

        story.append(Paragraph("9. DISCLAIMER", heading_style))
        story.append(Paragraph(payload["disclaimer"], body_style))

        document.build(story)

        return {
            "success": True,
            "message": "AI research PDF report generated successfully.",
            "file": output_path,
            "report": filename
        }

    except HTTPException:
        raise

    except Exception as error:

        print("[ERROR] AI research PDF generation failed:", error)

        raise HTTPException(
            status_code=500,
            detail="AI research PDF report generation failed: " + str(error)
        )


# ============================================================
# PDF REPORT ENDPOINT
#
# This endpoint is intentionally included now so the frontend
# can continue using /generate-report.
#
# If reportlab is installed, it generates a basic professional
# report from the analysis JSON.
# ============================================================

@app.post("/generate-report")
def generate_report(
    request: PatentRequest
):

    try:

        analysis = analyze_patent(
            request
        )

        resolved_country = resolve_country(request.country, request.text)
        jurisdiction_info = get_jurisdiction(resolved_country)

        try:

            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER
            from reportlab.platypus import (
                SimpleDocTemplate,
                Paragraph,
                Spacer,
                Table,
                TableStyle
            )

        except ImportError:

            raise HTTPException(
                status_code=500,
                detail=(
                    "ReportLab is not installed. "
                    "Run: pip install reportlab"
                )
            )

        reports_dir = os.path.join(
            BASE_DIR,
            "reports"
        )

        os.makedirs(
            reports_dir,
            exist_ok=True
        )

        filename = (
            "patent_analysis_report.pdf"
        )

        output_path = os.path.join(
            reports_dir,
            filename
        )

        styles = getSampleStyleSheet()

        title_style = styles["Title"]
        title_style.alignment = TA_CENTER

        heading_style = styles["Heading2"]
        body_style = styles["BodyText"]

        table_cell_style = ParagraphStyle(
            "ReportTableCell",
            parent=body_style,
            fontName="Helvetica",
            fontSize=8.5,
            leading=10.5,
            spaceAfter=0,
            wordWrap="CJK"
        )
        table_label_style = ParagraphStyle(
            "ReportTableLabel",
            parent=table_cell_style,
            fontName="Helvetica-Bold"
        )
        table_header_style = ParagraphStyle(
            "ReportTableHeader",
            parent=table_cell_style,
            fontName="Helvetica-Bold",
            alignment=TA_CENTER
        )

        document = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )

        story = []

        story.append(
            Paragraph(
                "PATENTAI",
                title_style
            )
        )

        story.append(
            Paragraph(
                "Patent Prior-Art Analysis Report",
                styles["Heading2"]
            )
        )

        story.append(
            Spacer(
                1,
                15
            )
        )

        information = analysis[
            "input_information"
        ]

        story.append(
            Paragraph(
                "1. INVENTION OVERVIEW",
                heading_style
            )
        )

        overview_data = [
            [Paragraph("Generated Title", table_label_style), Paragraph(xml_escape(str(information.get("generated_title", ""))), table_cell_style)],
            [Paragraph("Technical Field", table_label_style), Paragraph(xml_escape(str(information.get("technical_field", ""))), table_cell_style)],
            [Paragraph("Primary Domain", table_label_style), Paragraph(xml_escape(str(information.get("primary_domain", ""))), table_cell_style)],
            [Paragraph("Technologies", table_label_style), Paragraph(xml_escape(", ".join(information.get("technologies", [])) or "Not detected"), table_cell_style)],
            [Paragraph("Filing Jurisdiction", table_label_style), Paragraph(xml_escape(jurisdiction_info["country_name"] + " (" + jurisdiction_info["patent_office"] + ")"), table_cell_style)]
        ]

        table = Table(
            overview_data,
            colWidths=[
                130,
                350
            ]
        )

        table.setStyle(
            TableStyle([
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey
                ),

                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP"
                ),

                (
                    "FONTNAME",
                    (0, 0),
                    (0, -1),
                    "Helvetica-Bold"
                )
            ])
        )

        story.append(
            table
        )

        story.append(
            Spacer(
                1,
                15
            )
        )

        story.append(
            Paragraph(
                "2. KEY TECHNICAL CONCEPTS",
                heading_style
            )
        )

        concepts = information[
            "technical_concepts"
        ]

        if concepts:

            story.append(
                Paragraph(
                    xml_escape(" • ".join(concepts)),
                    body_style
                )
            )

        else:

            story.append(
                Paragraph(
                    "No explicit technical phrases detected.",
                    body_style
                )
            )

        story.append(
            Spacer(
                1,
                15
            )
        )

        story.append(
            Paragraph(
                "3. PRIOR-ART RESULTS",
                heading_style
            )
        )

        # Use Paragraph objects inside the table so long patent titles
        # wrap cleanly instead of overlapping the Similarity/Relevance columns.
        cell_style = ParagraphStyle(
            "ReportTableCell",
            parent=body_style,
            fontName="Helvetica",
            fontSize=8.5,
            leading=10.5,
            spaceAfter=0,
            wordWrap="CJK"
        )

        header_cell_style = ParagraphStyle(
            "ReportTableHeader",
            parent=body_style,
            fontName="Helvetica-Bold",
            fontSize=8.5,
            leading=10.5,
            spaceAfter=0,
            alignment=TA_CENTER
        )

        result_data = [
            [
                Paragraph("Rank", header_cell_style),
                Paragraph("Patent", header_cell_style),
                Paragraph("Similarity", header_cell_style),
                Paragraph("Relevance", header_cell_style)
            ]
        ]

        for result in analysis[
            "prior_art_results"
        ]:

            title = str(result.get("title", "Untitled Patent"))
            similarity = str(result.get("similarity", 0)) + "%"
            relevance = str(result.get("relevance_score", 0)) + "%"

            result_data.append([
                Paragraph(str(result.get("rank", "")), cell_style),
                Paragraph(title, cell_style),
                Paragraph(similarity, cell_style),
                Paragraph(relevance, cell_style)
            ])

        # A4 page width minus the 40pt left/right margins is 515pt.
        # These widths leave enough room for percentages while allowing
        # long patent names to wrap across multiple lines.
        result_table = Table(
            result_data,
            colWidths=[
                42,
                315,
                75,
                75
            ],
            repeatRows=1,
            hAlign="LEFT"
        )

        result_table.setStyle(
            TableStyle([
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.lightgrey
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP"
                ),
                (
                    "ALIGN",
                    (0, 1),
                    (0, -1),
                    "CENTER"
                ),
                (
                    "ALIGN",
                    (2, 1),
                    (3, -1),
                    "CENTER"
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5
                )
            ])
        )

        story.append(
            result_table
        )

        story.append(
            Spacer(
                1,
                15
            )
        )

        story.append(
            Paragraph(
                "4. RESEARCH REVIEW",
                heading_style
            )
        )

        review = analysis[
            "research_review"
        ]

        story.append(
            Paragraph(
                "<b>Overall Assessment:</b> "
                + review[
                    "overall_assessment"
                ],
                body_style
            )
        )

        story.append(
            Spacer(
                1,
                8
            )
        )

        story.append(
            Paragraph(
                "<b>Existing Work:</b> "
                + review[
                    "existing_work"
                ],
                body_style
            )
        )

        story.append(
            Spacer(
                1,
                8
            )
        )

        story.append(
            Paragraph(
                "<b>Recommendation:</b> "
                + review[
                    "research_recommendation"
                ],
                body_style
            )
        )

        story.append(
            Spacer(
                1,
                15
            )
        )

        story.append(
            Paragraph(
                "5. DISCLAIMER",
                heading_style
            )
        )

        story.append(
            Paragraph(
                analysis[
                    "disclaimer"
                ],
                body_style
            )
        )

        document.build(
            story
        )

        return {

            "success":
                True,

            "message":
                "Patent analysis PDF report generated successfully.",

            "file":
                output_path,

            "report":
                filename
        }

    except HTTPException:

        raise

    except Exception as error:

        print(
            "[ERROR] PDF generation failed:",
            error
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "PDF report generation failed: "
                + str(error)
            )
        )


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
def startup_event():

    print()
    print("=" * 60)
    print("PATENT AI BACKEND")
    print("=" * 60)

    print(
        "Backend directory:",
        BASE_DIR
    )

    print(
        "Model directory:",
        MODEL_DIR
    )

    load_models()

    print()
    print("=" * 60)
    print("PATENT AI BACKEND READY")
    print("=" * 60)

    print(
        "API: http://127.0.0.1:8000"
    )

    print(
        "Swagger: http://127.0.0.1:8000/docs"
    )

    print(
        "Analyze: POST /analyze"
    )

    print(
        "PDF Report: POST /generate-report"
    )

    print("=" * 60)


# ============================================================
# RUN DIRECTLY
# ============================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )