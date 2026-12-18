# ============================================================
# JURISDICTION / COUNTRY FILTER
#
# Lets a client say "I want to file this patent in India / the
# USA / the UK" (or leave it on Auto-detect) and adapts:
#
#   - which patent office + governing law is referenced
#   - which forms/route are needed to file
#   - typical official fee bands and pendency timelines
#   - the software-patentability caveat (this varies a LOT
#     between India, the US and the UK/EPO)
#   - the specification section labels used in the draft/report
#
# This is a rule-based, template lookup - not legal advice.
# ============================================================

import re


# ============================================================
# SUPPORTED JURISDICTIONS
# ============================================================

JURISDICTIONS = {

    "IN": {
        "code": "IN",
        "country_name": "India",
        "patent_office": "Indian Patent Office (Office of the Controller General "
                          "of Patents, Designs & Trade Marks - CGPDTM)",
        "governing_law": "The Patents Act, 1970 (as amended) and the Patent Rules, 2003",
        "filing_portal": "IPAIRS / e-filing at ipindiaonline.gov.in",
        "specification_terms": {
            "specification_full_name": "Complete Specification",
            "provisional_option": "Provisional Specification (Form 2)",
            "claims_label": "Claims",
            "abstract_label": "Abstract",
        },
        "filing_route": [
            "File Form 1 (Application for Grant of Patent) along with either "
            "a Provisional Specification (if the invention is still being "
            "finalized) or a Complete Specification (Form 2).",
            "If filed provisionally, the Complete Specification must follow "
            "within 12 months, or the application is treated as abandoned.",
            "File Form 3 (Statement and Undertaking under Section 8) if "
            "corresponding applications exist in other countries.",
            "File Form 5 (Declaration of Inventorship) along with the "
            "Complete Specification.",
            "Request examination via Form 18 (or Form 18A for expedited "
            "examination) - examination is NOT automatic in India.",
            "Respond to the First Examination Report (FER) within the "
            "prescribed period (typically 6 months, extendable).",
            "On acceptance, the application is published/granted and can "
            "be opposed (pre-grant/post-grant opposition) by third parties."
        ],
        "typical_pendency": "Roughly 2-4 years from filing to grant, depending "
                             "on the technology area and whether expedited "
                             "examination (Form 18A) is used.",
        "typical_official_fees": (
            "Government fees alone are roughly Rs. 1,600-8,000 for filing "
            "(varies by applicant type: natural person/startup/small "
            "entity/large entity) plus separate fees for examination "
            "request; attorney/agent fees are additional and vary widely."
        ),
        "software_patentability_note": (
            "Section 3(k) of the Patents Act, 1970 excludes 'a mathematical "
            "or business method or a computer programme per se or "
            "algorithms' from patentability. In practice, software tied to "
            "a specific technical hardware improvement or producing a "
            "verifiable technical effect (not just a computer program 'as "
            "such') stands a better chance - this is one of the most "
            "commonly raised objections by Indian examiners, so claims "
            "should be drafted around a concrete technical implementation "
            "rather than the algorithm alone."
        ),
        "local_novelty_note": (
            "India follows an absolute/worldwide novelty standard - prior "
            "disclosure anywhere in the world (including the applicant's "
            "own prior publication) can defeat novelty, subject to a "
            "narrow 12-month grace period for disclosures made by the "
            "true and first inventor at certain recognized exhibitions."
        ),
    },

    "US": {
        "code": "US",
        "country_name": "United States",
        "patent_office": "United States Patent and Trademark Office (USPTO)",
        "governing_law": "Title 35 of the United States Code (35 U.S.C.) and "
                          "37 CFR",
        "filing_portal": "USPTO Patent Center (EFS-Web successor)",
        "specification_terms": {
            "specification_full_name": "Specification",
            "provisional_option": "Provisional Application for Patent",
            "claims_label": "Claims",
            "abstract_label": "Abstract",
        },
        "filing_route": [
            "Optionally file a Provisional Application (no formal claims "
            "required, cheaper, establishes an early priority date) - "
            "must be followed by a Non-Provisional Application within 12 "
            "months to keep that priority date.",
            "File the Non-Provisional Utility Application: Specification "
            "(Field, Background, Summary, Detailed Description), at least "
            "one Claim, Abstract, Drawings (if needed), and an Oath/"
            "Declaration of inventorship.",
            "USPTO automatically queues the application for examination "
            "(no separate examination-request form like India/UK).",
            "Respond to Office Actions from the Examiner (typically "
            "3 months to respond, extendable up to 6 months with fees).",
            "On allowance, pay the Issue Fee to have the patent granted.",
            "Consider requesting Track One prioritized examination if "
            "faster grant is needed (additional fee)."
        ],
        "typical_pendency": "Roughly 18-30 months from filing to first "
                             "office action/allowance on average, longer in "
                             "crowded technology areas (software/AI/biotech).",
        "typical_official_fees": (
            "USPTO fees follow a 3-tier system (micro entity / small "
            "entity / large entity). As a rough order of magnitude, "
            "combined filing+search+examination fees run from roughly "
            "$400-$800 (micro entity) up to $1,700+ (large entity) for a "
            "non-provisional utility application, plus separate issue and "
            "maintenance fees; attorney fees are additional."
        ),
        "software_patentability_note": (
            "Under the Alice/Mayo framework (35 U.S.C. 101), an abstract "
            "idea (which can include many algorithms) implemented on a "
            "generic computer is not patent-eligible unless the claims "
            "recite an 'inventive concept' that amounts to significantly "
            "more than the abstract idea itself - e.g. a specific "
            "technical improvement to how a computer or network operates. "
            "The US is generally more permissive toward software/business-"
            "method patents than India, but Section 101 rejections are "
            "still very common for purely algorithmic claims."
        ),
        "local_novelty_note": (
            "The US is a first-inventor-to-file system (since the AIA) "
            "with a 12-month grace period for the inventor's own prior "
            "disclosures before the US filing date - this grace period is "
            "notably more generous than most other jurisdictions, but "
            "relying on it can still jeopardize foreign filing rights."
        ),
    },

    "GB": {
        "code": "GB",
        "country_name": "United Kingdom",
        "patent_office": "UK Intellectual Property Office (UKIPO)",
        "governing_law": "The Patents Act 1977 (as amended)",
        "filing_portal": "UKIPO online filing service",
        "specification_terms": {
            "specification_full_name": "Specification (Description + Claims)",
            "provisional_option": "Application without claims (to secure a "
                                   "filing date, claims added within 12 months)",
            "claims_label": "Claims",
            "abstract_label": "Abstract",
        },
        "filing_route": [
            "File Patents Form 1 together with the Description, at least "
            "one Claim (or a claim can follow later within 12 months), "
            "Drawings (if any) and Abstract to secure a filing date.",
            "File Form 9 (Request for a Search) and pay the search fee, "
            "normally within 12 months of the earliest filing date.",
            "Publication occurs automatically around 18 months after the "
            "earliest priority date.",
            "File Form 10 (Request for Substantive Examination) within "
            "6 months of publication.",
            "Respond to the Examiner's objections/Examination Reports.",
            "On allowance, the patent is granted and published as a B "
            "specification; renewal fees then fall due annually from the "
            "5th year."
        ],
        "typical_pendency": "Roughly 3-4.5 years from filing to grant in "
                             "the ordinary route (can be accelerated via "
                             "the UKIPO's Green Channel or combined search-"
                             "and-examination request).",
        "typical_official_fees": (
            "UKIPO official fees are comparatively low - roughly £20-£90 "
            "each for the application, search and examination fees "
            "(a little over £100 in total for a straightforward "
            "combined online filing), though patent attorney fees for "
            "drafting and prosecution are typically the larger cost."
        ),
        "software_patentability_note": (
            "Section 1(2) of the Patents Act 1977 excludes 'a program for "
            "a computer... as such' from patentability, mirroring Article "
            "52 EPC. UK courts apply the four-step Aerotel/Macrossan test "
            "to check whether a claimed computer program makes a genuine "
            "'technical contribution' beyond being a program as such - "
            "similar in spirit to India's Section 3(k) exclusion, and "
            "generally stricter than current US practice for pure "
            "software/algorithm claims."
        ),
        "local_novelty_note": (
            "The UK follows an absolute/worldwide novelty standard with "
            "essentially no general grace period for the applicant's own "
            "prior disclosures (narrow exceptions exist, e.g. certain "
            "official exhibitions or breach of confidence) - public "
            "disclosure before filing will normally destroy novelty."
        ),
    },

    "GENERIC": {
        "code": "GENERIC",
        "country_name": "Not specified / multiple jurisdictions",
        "patent_office": "Applicable national or regional patent office "
                          "(to be confirmed once a target country is chosen)",
        "governing_law": "Varies by jurisdiction",
        "filing_portal": "Varies by jurisdiction",
        "specification_terms": {
            "specification_full_name": "Specification",
            "provisional_option": "Provisional / priority application",
            "claims_label": "Claims",
            "abstract_label": "Abstract",
        },
        "filing_route": [
            "Choose the target country/countries for filing - filing "
            "requirements, forms and fees differ significantly between "
            "patent offices.",
            "Consider whether a single international route (a PCT "
            "application under the Patent Cooperation Treaty) makes sense "
            "if protection is wanted in several countries, since it "
            "preserves a filing date in ~150+ member states for up to "
            "30-31 months before national-phase entry.",
            "Prepare the specification (description, claims, abstract, "
            "drawings) to a standard acceptable in the intended office(s).",
            "File and prosecute the application through to grant in each "
            "chosen jurisdiction, responding to that office's examination "
            "reports.",
        ],
        "typical_pendency": "Varies significantly by jurisdiction and "
                             "technology area.",
        "typical_official_fees": (
            "Varies by jurisdiction; select a specific country filter "
            "(India / USA / UK) above for concrete fee bands."
        ),
        "software_patentability_note": (
            "Patentability of software/algorithms varies significantly by "
            "jurisdiction - e.g. stricter statutory exclusions in India "
            "(Section 3(k)) and the UK/EPO ('as such' exclusion, technical "
            "contribution test) versus a more permissive but still "
            "restrictive Alice/Mayo eligibility test in the US. Select a "
            "specific country to see the applicable rule."
        ),
        "local_novelty_note": (
            "Novelty standards (absolute/worldwide vs. grace periods for "
            "self-disclosure) vary by jurisdiction - select a specific "
            "country to see the applicable rule."
        ),
    },
}


ALIASES = {
    "IN": "IN", "INDIA": "IN", "BHARAT": "IN", "IPINDIA": "IN",

    "US": "US", "USA": "US", "U.S.": "US", "U.S.A.": "US",
    "UNITED STATES": "US", "UNITED STATES OF AMERICA": "US",
    "AMERICA": "US", "USPTO": "US",

    "GB": "GB", "UK": "GB", "U.K.": "GB", "BRITAIN": "GB",
    "UNITED KINGDOM": "GB", "ENGLAND": "GB", "SCOTLAND": "GB",
    "WALES": "GB", "NORTHERN IRELAND": "GB", "UKIPO": "GB",

    "GENERIC": "GENERIC", "AUTO": "GENERIC", "OTHER": "GENERIC",
    "": "GENERIC",
}


# ============================================================
# RESOLVE / DETECT
# ============================================================

def normalize_country_code(country):
    """
    Accepts loose user input ('india', 'IN', 'usa', 'United
    Kingdom', None, ...) and maps it to one of the supported
    internal codes: IN / US / GB / GENERIC.
    """

    if not country:
        return "GENERIC"

    key = str(country).strip().upper()

    return ALIASES.get(key, "GENERIC")


_DETECT_PATTERNS = {

    "IN": [
        r"\bindia\b", r"\bindian\b", r"\bcgpdtm\b", r"\bipindia\b",
        r"\bsection\s*3\s*\(\s*k\s*\)\b", r"\bcontroller general of patents\b"
    ],

    "US": [
        r"\busa\b", r"\bu\.s\.a?\.\b", r"\bunited states\b", r"\buspto\b",
        r"\bamerica\b", r"\b35\s*u\.?s\.?c\.?\b"
    ],

    "GB": [
        r"\buk\b", r"\bu\.k\.\b", r"\bunited kingdom\b", r"\bukipo\b",
        r"\bbritain\b", r"\bengland\b"
    ],
}


def detect_country_from_text(text):
    """
    Best-effort auto-detection of the intended filing country
    from the free-text idea/prompt itself (e.g. "...I want to
    file this in India" or "...for the US market"). Falls back
    to GENERIC if nothing is confidently detected.
    """

    if not text:
        return "GENERIC"

    lowered = str(text).lower()

    scores = {"IN": 0, "US": 0, "GB": 0}

    for code, patterns in _DETECT_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, lowered):
                scores[code] += 1

    best_code = max(scores, key=scores.get)

    if scores[best_code] == 0:
        return "GENERIC"

    return best_code


def resolve_country(requested_country, text=""):
    """
    Main entry point used by the API layer.

    - If the client explicitly picked a supported country
      (IN/US/GB), that wins.
    - If the client asked for auto-detect (None / "" / "AUTO" /
      "GENERIC"), try to detect it from the idea text; otherwise
      fall back to GENERIC (jurisdiction-neutral) guidance.
    """

    normalized = normalize_country_code(requested_country)

    if normalized != "GENERIC":
        return normalized

    detected = detect_country_from_text(text)

    return detected


def get_jurisdiction(country_code):
    """
    Returns the jurisdiction info dict for a resolved country
    code, defaulting safely to GENERIC for anything unknown.
    """

    return JURISDICTIONS.get(
        str(country_code).upper(),
        JURISDICTIONS["GENERIC"]
    )


def list_supported_countries():
    """
    Small helper for a /countries endpoint or frontend dropdown -
    returns the list of real (non-generic) filterable countries.
    """

    return [
        {"code": code, "name": info["country_name"]}
        for code, info in JURISDICTIONS.items()
        if code != "GENERIC"
    ]
