import re


# ---------------------------------------------------------
# TECHNOLOGY KEYWORDS
# ---------------------------------------------------------

TECHNOLOGY_KEYWORDS = {
    "Artificial Intelligence": [
        "artificial intelligence",
        "ai",
        "intelligent system",
        "intelligent",
    ],
    "Machine Learning": [
        "machine learning",
        "ml",
        "classification",
        "prediction",
        "predictive",
    ],
    "Deep Learning": [
        "deep learning",
        "neural network",
        "cnn",
        "convolutional neural network",
        "transformer",
    ],
    "Computer Vision": [
        "computer vision",
        "image processing",
        "image recognition",
        "object detection",
        "image analysis",
    ],
    "Internet of Things": [
        "iot",
        "internet of things",
        "sensor",
        "sensors",
        "smart device",
    ],
    "Blockchain": [
        "blockchain",
        "distributed ledger",
        "smart contract",
        "cryptocurrency",
    ],
    "Robotics": [
        "robot",
        "robotic",
        "robotics",
        "autonomous robot",
    ],
    "Cloud Computing": [
        "cloud",
        "cloud computing",
        "cloud server",
        "cloud storage",
    ],
    "Cybersecurity": [
        "cybersecurity",
        "encryption",
        "authentication",
        "security",
        "intrusion detection",
    ],
}


# ---------------------------------------------------------
# DOMAIN KEYWORDS
# ---------------------------------------------------------

DOMAIN_KEYWORDS = {
    "Agriculture": [
        "agriculture",
        "crop",
        "crops",
        "farmland",
        "farm",
        "plant",
        "soil",
        "fertilizer",
        "pesticide",
        "irrigation",
        "harvest",
    ],
    "Healthcare": [
        "healthcare",
        "medical",
        "patient",
        "disease",
        "diagnosis",
        "hospital",
        "medicine",
        "treatment",
        "doctor",
    ],
    "Finance": [
        "bank",
        "banking",
        "finance",
        "financial",
        "payment",
        "transaction",
        "credit",
        "loan",
    ],
    "Education": [
        "education",
        "student",
        "teacher",
        "learning",
        "school",
        "university",
        "classroom",
    ],
    "Automotive": [
        "vehicle",
        "car",
        "automobile",
        "automotive",
        "driving",
        "driver",
        "engine",
    ],
    "Energy": [
        "energy",
        "solar",
        "battery",
        "electricity",
        "power",
        "renewable",
        "wind",
    ],
    "Manufacturing": [
        "manufacturing",
        "factory",
        "production",
        "industrial",
        "machine",
        "assembly",
    ],
}


# ---------------------------------------------------------
# TEXT PREPROCESSING
# ---------------------------------------------------------

def preprocess_text(text):
    """
    Basic NLP preprocessing.
    Converts text to lowercase and removes unnecessary
    characters.
    """

    text = text.lower()

    # Remove special characters
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ---------------------------------------------------------
# KEYWORD EXTRACTION
# ---------------------------------------------------------

def extract_keywords(text, max_keywords=15):
    """
    Extract important words from the patent description.
    """

    processed_text = preprocess_text(text)

    words = processed_text.split()

    # Basic stopword list
    stopwords = {
        "the",
        "a",
        "an",
        "and",
        "or",
        "of",
        "to",
        "for",
        "in",
        "on",
        "with",
        "using",
        "use",
        "system",
        "method",
        "device",
        "based",
        "is",
        "are",
        "this",
        "that",
    }

    keywords = []

    for word in words:

        if (
            len(word) > 3
            and word not in stopwords
            and word not in keywords
        ):
            keywords.append(word)

    return keywords[:max_keywords]


# ---------------------------------------------------------
# TECHNOLOGY DETECTION
# ---------------------------------------------------------

def detect_technologies(text):

    processed_text = preprocess_text(text)

    technologies = []

    for technology, keywords in TECHNOLOGY_KEYWORDS.items():

        for keyword in keywords:

            if keyword in processed_text:

                if technology not in technologies:
                    technologies.append(technology)

                break

    return technologies


# ---------------------------------------------------------
# DOMAIN DETECTION
# ---------------------------------------------------------

def detect_domains(text):

    processed_text = preprocess_text(text)

    domains = []

    for domain, keywords in DOMAIN_KEYWORDS.items():

        for keyword in keywords:

            if keyword in processed_text:

                if domain not in domains:
                    domains.append(domain)

                break

    return domains


# ---------------------------------------------------------
# COMPLETE PATENT UNDERSTANDING
# ---------------------------------------------------------

def analyze_patent_understanding(text):

    processed_text = preprocess_text(text)

    keywords = extract_keywords(text)

    technologies = detect_technologies(text)

    domains = detect_domains(text)

    # If nothing is detected
    if not domains:
        domains = ["General Technology"]

    if not technologies:
        technologies = ["General Technology"]

    return {
        "processed_text": processed_text,
        "keywords": keywords,
        "technologies": technologies,
        "domains": domains,
    }