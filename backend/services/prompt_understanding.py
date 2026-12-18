# ============================================================
# PROMPT UNDERSTANDING
# Patent Analysis NLP System
# ============================================================

import re


# ============================================================
# INTENT KEYWORDS
# ============================================================

INTENT_KEYWORDS = {

    "similarity": [
        "similar",
        "similarity",
        "similar patents",
        "related patents",
        "find patents",
        "search patents",
        "matching patents",
        "patent overlap",
        "prior art",
        "prior-art"
    ],

    "comparison": [
        "compare",
        "comparison",
        "difference",
        "differences",
        "compare with",
        "compare against",
        "comparison with",
        "similarities and differences"
    ],

    "summary": [
        "summarize",
        "summary",
        "summarise",
        "overview",
        "brief explanation",
        "explain this patent"
    ],

    "recommendation": [
        "recommend",
        "recommendation",
        "recommendations",
        "suggest",
        "suggestion",
        "suggestions",
        "what should i do",
        "improvement",
        "improvements"
    ],

    "report": [
        "report",
        "documentation",
        "document",
        "detailed report",
        "analysis report",
        "generate report",
        "generate documentation"
    ],

    "development_steps": [
        "development steps",
        "implementation steps",
        "steps",
        "how to develop",
        "how to implement",
        "development process",
        "implementation process",
        "build this system",
        "develop this system"
    ]

}


# ============================================================
# NORMALIZE TEXT
# ============================================================

def normalize_prompt(text):

    text = str(text).lower()

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# DETECT INTENTS
# ============================================================

def detect_intents(prompt):

    prompt = normalize_prompt(prompt)

    intents = []

    for intent, keywords in INTENT_KEYWORDS.items():

        for keyword in keywords:

            if keyword in prompt:

                if intent not in intents:
                    intents.append(intent)

                break

    # --------------------------------------------------------
    # Default behavior
    # --------------------------------------------------------

    if not intents:

        intents.append("similarity")

    return intents


# ============================================================
# DETECT TOP N
# ============================================================

def detect_top_n(prompt, default=5):

    prompt = normalize_prompt(prompt)

    patterns = [

        r"top\s+(\d+)",

        r"first\s+(\d+)",

        r"(\d+)\s+similar\s+patents",

        r"(\d+)\s+patents"

    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            prompt
        )

        if match:

            try:

                value = int(
                    match.group(1)
                )

                return max(
                    1,
                    min(value, 20)
                )

            except ValueError:

                pass

    return default


# ============================================================
# CHECK REPORT REQUEST
# ============================================================

def wants_report(prompt):

    prompt = normalize_prompt(prompt)

    report_words = [

        "report",
        "documentation",
        "document",
        "pdf",
        "detailed report",
        "analysis report"

    ]

    return any(
        word in prompt
        for word in report_words
    )


# ============================================================
# CHECK RECOMMENDATION REQUEST
# ============================================================

def wants_recommendations(prompt):

    prompt = normalize_prompt(prompt)

    recommendation_words = [

        "recommend",
        "recommendation",
        "recommendations",
        "suggest",
        "suggestion",
        "suggestions",
        "improvement",
        "improvements"

    ]

    return any(
        word in prompt
        for word in recommendation_words
    )


# ============================================================
# COMPLETE PROMPT ANALYSIS
# ============================================================

def analyze_user_prompt(
    prompt,
    default_top_n=5
):

    normalized_prompt = normalize_prompt(
        prompt
    )

    intents = detect_intents(
        normalized_prompt
    )

    top_n = detect_top_n(
        normalized_prompt,
        default_top_n
    )

    report_required = wants_report(
        normalized_prompt
    )

    recommendations_required = (
        wants_recommendations(
            normalized_prompt
        )
    )

    return {

        "original_prompt": prompt,

        "normalized_prompt":
            normalized_prompt,

        "intents": intents,

        "similarity_requested":
            "similarity" in intents,

        "comparison_requested":
            "comparison" in intents,

        "summary_requested":
            "summary" in intents,

        "recommendation_requested":
            recommendations_required,

        "report_requested":
            report_required,

        "development_steps_requested":
            "development_steps" in intents,

        "top_n": top_n

    }