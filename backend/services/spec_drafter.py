# ============================================================
# SPECIFICATION DRAFTER
#
# Turns the idea text + AI understanding + prior-art results
# into a STARTING DRAFT of the actual sections a real patent
# specification needs:
#
#   - Title
#   - Field of the Invention
#   - Background / Problem
#   - Summary of the Invention
#   - Detailed Description
#   - Claims (draft, numbered)
#   - Abstract
#
# This is template-based (rule-based), not fetched from the
# internet, and is explicitly a DRAFT - a real filing needs a
# patent agent/attorney to review and rewrite the claims.
#
# COUNTRY / JURISDICTION FILTER
# -----------------------------
# The draft also adapts to the jurisdiction the client wants to
# file in (India / USA / UK / generic-multi-jurisdiction), via
# services.jurisdiction. This changes the software-patentability
# caveat, the specification section labels and the filing route
# shown alongside the draft, without changing the core drafting
# logic above.
# ============================================================

from services.jurisdiction import get_jurisdiction, resolve_country


def draft_field_of_invention(understanding):

    technical_field = understanding.get(
        "technical_field",
        "Technology / Engineering"
    )

    return (
        "The present invention relates generally to the field of " +
        technical_field +
        ", and more particularly to systems and methods as described "
        "herein."
    )


def draft_background(understanding, local_results):

    domain_text = understanding.get("primary_domain", "this field")

    if domain_text == "Not detected":
        domain_text = "this field"

    background = (
        "Existing solutions in " + domain_text + " address related "
        "problems, but typically do not combine all of the features "
        "described in the present invention. "
    )

    if local_results:

        closest = local_results[0]

        background += (
            "For example, prior work such as '" +
            closest["title"] +
            "' addresses a related problem, but differs from the "
            "present invention in its specific approach and "
            "implementation. "
        )

    background += (
        "There remains a need for an improved system/method that "
        "overcomes the limitations of such existing approaches."
    )

    return background


def draft_summary(text, understanding):

    keywords = understanding.get("keywords", [])[:5]

    keyword_text = (
        ", ".join(keywords)
        if keywords
        else "the features described below"
    )

    return (
        "The present invention provides a system and/or method "
        "involving " + keyword_text + ". In one embodiment, the "
        "invention operates substantially as follows: " +
        text.strip() +
        " The above summary is illustrative only and is not intended "
        "to limit the scope of the invention in any way."
    )


def draft_detailed_description(text, understanding):

    technologies = understanding.get("technologies", [])
    concepts = understanding.get("technical_concepts", [])

    description = (
        "In accordance with one embodiment, the invention is "
        "described in detail as follows.\n\n" +
        text.strip() +
        "\n\n"
    )

    if technologies:
        description += (
            "In some embodiments, the invention may employ or "
            "integrate with technologies including " +
            ", ".join(technologies) +
            ".\n\n"
        )

    if concepts:
        description += (
            "Key technical concepts relevant to the operation of the "
            "invention include " +
            ", ".join(concepts) +
            ".\n\n"
        )

    description += (
        "It will be understood by a person skilled in the art that "
        "the specific components, arrangement, and steps described "
        "above are exemplary, and that variations, additions, or "
        "omissions may be made without departing from the scope of "
        "the invention."
    )

    return description


def classify_patent_type(text, understanding, country="GENERIC"):
    """
    Suggests which broad patent category the idea most likely
    fits, based on simple keyword signals. This is a suggestion
    to guide the person, not a legal classification.

    `country` (IN/US/GB/GENERIC) tailors the software-patent
    caveat to the client's chosen filing jurisdiction.
    """

    jurisdiction = get_jurisdiction(country)

    lowered = text.lower()

    design_signals = [
        "design", "shape", "ornamental", "appearance", "aesthetic",
        "visual look", "pattern on", "surface pattern"
    ]

    process_signals = [
        "method of", "process of", "process for", "steps of",
        "a method for", "procedure for", "technique for", "algorithm for"
    ]

    software_signals = [
        "software", "application", "app", "algorithm", "machine learning",
        "artificial intelligence", "ai model", "computer program",
        "mobile app", "website", "platform", "api", "database"
    ]

    plant_signals = [
        "plant variety", "new plant", "hybrid plant", "genetically "
        "modified plant", "crop variety"
    ]

    def has_any(signals):
        return any(signal in lowered for signal in signals)

    if has_any(design_signals):
        return {
            "type": "Design Patent",
            "reason": (
                "Your description emphasizes visual appearance, shape, "
                "or ornamental features rather than how something "
                "functions, which is what design patents protect."
            )
        }

    if has_any(plant_signals):
        return {
            "type": "Plant Patent",
            "reason": (
                "Your description mentions a new or distinct plant "
                "variety, which falls under plant patents in most "
                "jurisdictions."
            )
        }

    if has_any(software_signals):
        return {
            "type": "Software / Computer-Implemented Invention",
            "reason": (
                "Your description centers on software, an algorithm, "
                "or a computer-implemented process. These can be "
                "patentable in many jurisdictions if they produce a "
                "concrete technical effect, but rules vary by country. "
                "For " + jurisdiction["country_name"] + " specifically: " +
                jurisdiction["software_patentability_note"] +
                " This is worth confirming with a registered patent agent."
            )
        }

    if has_any(process_signals):
        return {
            "type": "Utility Patent - Process/Method",
            "reason": (
                "Your description reads primarily as a sequence of "
                "steps or a method for achieving a result, which "
                "utility patents cover under the 'process' category."
            )
        }

    technologies = understanding.get("technologies", [])

    if technologies:
        return {
            "type": "Utility Patent - Apparatus/System",
            "reason": (
                "Your description centers on a physical or technical "
                "system/apparatus (involving " + technologies[0] +
                "), which utility patents cover under the "
                "'machine/apparatus' category."
            )
        }

    return {
        "type": "Utility Patent (general)",
        "reason": (
            "Your description doesn't strongly signal a specific "
            "sub-category, so a general utility patent (the most "
            "common type, covering new and useful processes, machines, "
            "or compositions of matter) is the most likely starting "
            "point - confirm with a patent agent."
        )
    }


def draft_claims(understanding):

    generated_title = understanding.get("generated_title", "the invention")
    technologies = understanding.get("technologies", [])
    keywords = understanding.get("keywords", [])[:3]

    claims = []

    # Claim 1 - broad independent claim

    claims.append(
        "1. A system/method comprising: " +
        (
            "; ".join(
                "a component configured to perform functions related to " + k
                for k in keywords
            )
            if keywords
            else "one or more components configured to carry out "
                 "the functions of " + generated_title
        ) +
        "; wherein the system/method achieves the stated technical "
        "effect of the invention."
    )

    # Claim 2 - dependent, narrows using a technology

    if technologies:
        claims.append(
            "2. The system/method of claim 1, further comprising the "
            "use of " + technologies[0] +
            " to implement at least one of the recited components."
        )
    else:
        claims.append(
            "2. The system/method of claim 1, wherein the components "
            "are implemented using a combination of hardware and "
            "software modules configured to communicate with one "
            "another."
        )

    # Claim 3 - dependent, method/process framing

    claims.append(
        "3. A method of operating the system of claim 1, comprising "
        "the steps of: receiving input data; processing the input "
        "data using the components recited in claim 1; and producing "
        "an output reflecting the technical effect of the invention."
    )

    return claims


def draft_abstract(understanding):

    summary = understanding.get("summary", "")
    generated_title = understanding.get("generated_title", "The invention")

    abstract = generated_title + ". " + summary

    # Patent abstracts are conventionally kept short (~150 words).

    words = abstract.split()

    if len(words) > 150:
        abstract = " ".join(words[:150]) + "..."

    return abstract


def default_build_steps(understanding, country="GENERIC"):
    """
    Fallback step-by-step guide used when the Groq API is not
    configured or fails. Generic but still grounded in the
    detected technical field, with the final filing step
    tailored to the chosen country/jurisdiction.
    """

    technical_field = understanding.get("technical_field", "your invention")
    jurisdiction = get_jurisdiction(country)

    return [
        {
            "title": "Document the invention thoroughly",
            "description": (
                "Write down every technical detail: the problem it "
                "solves, how it works, the components/steps involved, "
                "and any variations you've considered for " +
                technical_field + "."
            )
        },
        {
            "title": "Review the prior art above",
            "description": (
                "Read through the local and live prior-art matches "
                "and related papers found. Note exactly how your idea "
                "differs from the closest ones."
            )
        },
        {
            "title": "Write the Field of the Invention",
            "description": (
                "State the general technical area your invention "
                "belongs to, using the closest matching prior art as "
                "a reference point for scope."
            )
        },
        {
            "title": "Write the Background",
            "description": (
                "Describe the problem with existing solutions "
                "(referencing the prior art found) and why a better "
                "approach is needed."
            )
        },
        {
            "title": "Write the Summary and Detailed Description",
            "description": (
                "Explain what your invention does at a high level, "
                "then describe exactly how it works, step by step or "
                "component by component."
            )
        },
        {
            "title": "Draft the claims",
            "description": (
                "Start with one broad claim covering the core idea, "
                "then add narrower claims covering specific features "
                "that differentiate it from the prior art."
            )
        },
        {
            "title": "Write the Abstract",
            "description": (
                "Summarize the invention and its main technical "
                "effect in under ~150 words."
            )
        },
        {
            "title": "Get it reviewed before filing",
            "description": (
                "Have a registered patent agent/attorney review the "
                "specification and, especially, the claims before any "
                "real submission."
            )
        },
        {
            "title": "File with " + jurisdiction["patent_office"],
            "description": (
                "For " + jurisdiction["country_name"] + ", the typical "
                "route is: " +
                " Then: ".join(jurisdiction["filing_route"][:2]) +
                " (see the full jurisdiction & filing route section of "
                "this report for every step, fees and timeline)."
            )
        }
    ]


def build_specification_draft(text, understanding, local_results, country="GENERIC"):
    """
    Returns a dict with every major section of a patent
    specification, pre-filled as an editable starting draft.

    `country` is the client's chosen filing jurisdiction filter
    (IN / US / GB, or GENERIC/None for auto-detect or "not
    decided yet"). It is resolved against services.jurisdiction,
    which also auto-detects a country from the idea text itself
    when the client hasn't explicitly picked one.
    """

    resolved_country = resolve_country(country, text)
    jurisdiction = get_jurisdiction(resolved_country)

    return {
        "patent_type": classify_patent_type(text, understanding, resolved_country),
        "title": understanding.get("generated_title", "Untitled Invention"),
        "field_of_invention": draft_field_of_invention(understanding),
        "background": draft_background(understanding, local_results),
        "summary": draft_summary(text, understanding),
        "detailed_description": draft_detailed_description(text, understanding),
        "claims": draft_claims(understanding),
        "abstract": draft_abstract(understanding),
        "country": resolved_country,
        "jurisdiction": jurisdiction,
        "drafting_note": (
            "This specification is an AI-generated STARTING DRAFT only. "
            "It is written from your idea description and research "
            "results to save you time, but the claims in particular "
            "must be reviewed and rewritten by a registered patent "
            "agent/attorney before any real filing - claim wording is "
            "what legally defines the scope of protection. Filing "
            "guidance shown is for " + jurisdiction["country_name"] + "."
        )
    }
