# ============================================================
# LIVE RESEARCH SERVICE
#
# Provides:
#   1. Related academic papers
#   2. Live prior-art patents
#   3. Research/novelty suggestions
#
# Designed to NEVER crash the main PatentAI analysis.
# ============================================================

import requests
from urllib.parse import quote_plus


# ============================================================
# CONFIGURATION
# ============================================================

SEMANTIC_SCHOLAR_URL = (
    "https://api.semanticscholar.org/graph/v1/paper/search"
)

GOOGLE_PATENTS_URL = "https://patents.google.com/xhr/query"

REQUEST_TIMEOUT = 20

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 "
        "Chrome/151.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json,text/plain,*/*",
}


# ============================================================
# BUILD SEARCH QUERY
# ============================================================

def build_search_query(understanding, max_terms=8):

    terms = []

    primary_domain = understanding.get("primary_domain")

    if primary_domain:
        if str(primary_domain).strip().lower() not in [
            "not detected",
            "unknown",
            "none",
            "n/a"
        ]:
            terms.append(str(primary_domain).strip())

    technologies = understanding.get("technologies", [])

    if isinstance(technologies, list):
        terms.extend(
            [str(x).strip() for x in technologies[:3] if x]
        )

    keywords = understanding.get("keywords", [])

    if isinstance(keywords, list):
        terms.extend(
            [str(x).strip() for x in keywords if x]
        )

    generated_title = understanding.get("generated_title")

    # Remove duplicates while preserving order
    seen = set()
    query_terms = []

    for term in terms:

        clean_term = str(term).strip()

        if not clean_term:
            continue

        key = clean_term.lower()

        if key not in seen:
            seen.add(key)
            query_terms.append(clean_term)

    if query_terms:
        return " ".join(query_terms[:max_terms])

    if generated_title:
        return str(generated_title).strip()

    return ""


# ============================================================
# SEMANTIC SCHOLAR
# ============================================================

def fetch_research_papers(query, limit=6):

    if not query:
        return {
            "error": "Empty research search query.",
            "papers": []
        }

    # Keep the query reasonably short
    query = str(query).strip()[:300]

    try:

        response = requests.get(
            SEMANTIC_SCHOLAR_URL,
            params={
                "query": query,
                "limit": min(int(limit), 10),
                "fields": (
                    "title,"
                    "abstract,"
                    "year,"
                    "authors,"
                    "url,"
                    "venue,"
                    "citationCount,"
                    "externalIds"
                )
            },
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )

        # Explicit handling for rate limits
        if response.status_code == 429:

            return {
                "error": (
                    "Academic paper service is temporarily rate-limited. "
                    "Please try again in a moment."
                ),
                "papers": []
            }

        response.raise_for_status()

        try:
            data = response.json()
        except ValueError:

            return {
                "error": (
                    "Academic paper service returned an invalid response."
                ),
                "papers": []
            }

    except requests.Timeout:

        return {
            "error": (
                "Academic paper search timed out. "
                "Please try again."
            ),
            "papers": []
        }

    except requests.ConnectionError:

        return {
            "error": (
                "Could not connect to the academic paper service."
            ),
            "papers": []
        }

    except requests.RequestException as error:

        return {
            "error": (
                "Academic paper search failed: "
                + str(error)
            ),
            "papers": []
        }

    papers = []

    for paper in data.get("data", []):

        if not isinstance(paper, dict):
            continue

        authors = []

        for author in paper.get("authors", []) or []:

            if isinstance(author, dict):

                name = author.get("name")

                if name:
                    authors.append(str(name))

        abstract = paper.get("abstract") or ""

        paper_url = paper.get("url")

        if not paper_url:

            external_ids = paper.get("externalIds") or {}

            doi = external_ids.get("DOI")

            if doi:
                paper_url = (
                    "https://doi.org/" +
                    str(doi)
                )

        papers.append({

            "title": (
                paper.get("title")
                or "Untitled research paper"
            ),

            "authors": authors[:5],

            "year": paper.get("year"),

            "venue": (
                paper.get("venue")
                or "Academic publication"
            ),

            "citations": (
                paper.get("citationCount")
                if paper.get("citationCount") is not None
                else 0
            ),

            "url": paper_url,

            "abstract": str(abstract)[:600]
        })

    return {
        "error": None,
        "papers": papers
    }


# ============================================================
# LIVE PATENTS
# ============================================================

def fetch_live_patents(query, limit=6):

    if not query:
        return {
            "error": "Empty patent search query.",
            "patents": []
        }

    query = str(query).strip()[:300]

    try:

        response = requests.get(
            GOOGLE_PATENTS_URL,
            params={
                "url": "q=" + quote_plus(query)
            },
            headers=HEADERS,
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 429:

            return {
                "error": (
                    "Patent search service is temporarily "
                    "rate-limited."
                ),
                "patents": []
            }

        response.raise_for_status()

        try:
            data = response.json()

        except ValueError:

            return {
                "error": (
                    "Patent search service returned an "
                    "invalid response."
                ),
                "patents": []
            }

    except requests.Timeout:

        return {
            "error": (
                "Live patent search timed out."
            ),
            "patents": []
        }

    except requests.ConnectionError:

        return {
            "error": (
                "Could not connect to the live patent service."
            ),
            "patents": []
        }

    except requests.RequestException as error:

        return {
            "error": (
                "Live patent search failed: "
                + str(error)
            ),
            "patents": []
        }

    patents = []

    results = data.get("results", {})

    if not isinstance(results, dict):
        results = {}

    clusters = results.get("cluster", [])

    if not isinstance(clusters, list):
        clusters = []

    for group in clusters:

        if not isinstance(group, dict):
            continue

        items = group.get("result", [])

        if not isinstance(items, list):
            continue

        for item in items:

            if not isinstance(item, dict):
                continue

            patent = item.get("patent")

            if not isinstance(patent, dict):
                continue

            publication_number = (
                patent.get("publication_number")
                or ""
            )

            patent_url = (
                "https://patents.google.com/patent/"
                + str(publication_number)
                if publication_number
                else
                "https://patents.google.com/?q="
                + quote_plus(query)
            )

            patents.append({

                "title": (
                    patent.get("title")
                    or "Untitled patent"
                ),

                "publication_number":
                    publication_number,

                "assignee":
                    patent.get("assignee"),

                "inventor":
                    patent.get("inventor"),

                "priority_date":
                    patent.get("priority_date"),

                "filing_date":
                    patent.get("filing_date"),

                "grant_date":
                    patent.get("grant_date"),

                "snippet":
                    patent.get("snippet") or "",

                "url":
                    patent_url
            })

            if len(patents) >= limit:
                break

        if len(patents) >= limit:
            break

    return {
        "error": None,
        "patents": patents
    }


# ============================================================
# GENERATE IDEA SUGGESTIONS
# ============================================================

def generate_idea_suggestions(
    understanding,
    local_results,
    live_patents_result,
    papers_result
):

    suggestions = []

    # ========================================================
    # LOCAL PATENT SIGNAL
    # ========================================================

    top_local_score = 0

    if local_results:

        try:
            top_local_score = float(
                local_results[0].get(
                    "relevance_score",
                    0
                )
            )

        except (ValueError, TypeError):

            top_local_score = 0

    if top_local_score >= 70:

        suggestions.append(
            "Your idea has strong similarity with existing "
            "patented work in the local dataset. Focus on the "
            "specific technical features that differentiate your "
            "idea from the closest patents."
        )

    elif top_local_score >= 40:

        suggestions.append(
            "Your idea shows moderate similarity with existing "
            "patents. Consider narrowing the claims around a "
            "specific implementation, use case, or technical "
            "improvement."
        )

    else:

        suggestions.append(
            "The local patent dataset shows relatively low "
            "similarity. This is an encouraging early signal, "
            "but it does not by itself establish novelty."
        )

    # ========================================================
    # LIVE PATENT SIGNAL
    # ========================================================

    live_patents = (
        live_patents_result.get("patents", [])
        if isinstance(live_patents_result, dict)
        else []
    )

    patent_error = (
        live_patents_result.get("error")
        if isinstance(live_patents_result, dict)
        else None
    )

    if patent_error:

        suggestions.append(
            "Live patent search is temporarily unavailable. "
            "The local patent analysis has still been completed. "
            "You can retry the live search later."
        )

    elif live_patents:

        suggestions.append(
            "The live patent search found "
            + str(len(live_patents))
            + " potentially related patent record(s). "
            "Review their claims, dates, inventors and assignees "
            "to determine whether they represent relevant "
            "prior art."
        )

    else:

        suggestions.append(
            "No closely matching live patent records were "
            "returned for the current search terms. This does "
            "not guarantee novelty; alternative technical "
            "terminology should also be searched."
        )

    # ========================================================
    # ACADEMIC PAPER SIGNAL
    # ========================================================

    papers = (
        papers_result.get("papers", [])
        if isinstance(papers_result, dict)
        else []
    )

    paper_error = (
        papers_result.get("error")
        if isinstance(papers_result, dict)
        else None
    )

    if paper_error:

        # IMPORTANT:
        # Do not expose raw API errors to the UI.
        suggestions.append(
            "Related academic research is temporarily "
            "unavailable. The PatentAI analysis can still "
            "continue normally. You can retry the research "
            "search later."
        )

    elif papers:

        recent_papers = []

        for paper in papers:

            year = paper.get("year")

            try:

                if year and int(year) >= 2022:
                    recent_papers.append(paper)

            except (ValueError, TypeError):

                pass

        if recent_papers:

            suggestions.append(
                "Recent academic research was found in this "
                "area. Reviewing these papers can help identify "
                "existing approaches, technical gaps and possible "
                "improvements for your proposed work."
            )

        else:

            suggestions.append(
                "Related academic papers were found, although "
                "the returned results are not especially recent. "
                "Review them for background and compare them "
                "with newer patent literature."
            )

    else:

        suggestions.append(
            "No closely related academic papers were returned "
            "for the current search terms. Try broader or "
            "alternative technical terminology."
        )

    # ========================================================
    # KEYWORD SUGGESTION
    # ========================================================

    keywords = understanding.get(
        "keywords",
        []
    )

    if isinstance(keywords, list):

        keywords = [
            str(k).strip()
            for k in keywords[:6]
            if str(k).strip()
        ]

    else:

        keywords = []

    if keywords:

        suggestions.append(
            "Important search terms identified from your idea: "
            + ", ".join(keywords)
            + ". Re-running the search with synonyms or "
              "alternative technical terms can reveal additional "
              "prior art."
        )

    return suggestions


# ============================================================
# COMPLETE LIVE RESEARCH PIPELINE
#
# This helper can be called directly from main.py.
# ============================================================

def run_live_research(
    understanding,
    local_results=None,
    patent_limit=6,
    paper_limit=6
):

    if local_results is None:
        local_results = []

    # --------------------------------------------------------
    # Build query
    # --------------------------------------------------------

    query = build_search_query(understanding)

    # --------------------------------------------------------
    # Always return a valid structure
    # --------------------------------------------------------

    result = {
        "query": query,

        "papers": [],
        "patents": [],

        "papers_error": None,
        "patents_error": None,

        "suggestions": []
    }

    if not query:

        result["papers_error"] = (
            "A research query could not be generated from the idea."
        )

        result["patents_error"] = (
            "A patent search query could not be generated from the idea."
        )

        result["suggestions"] = generate_idea_suggestions(
            understanding,
            local_results,
            {
                "error": result["patents_error"],
                "patents": []
            },
            {
                "error": result["papers_error"],
                "papers": []
            }
        )

        return result

    # --------------------------------------------------------
    # Fetch papers
    # --------------------------------------------------------

    papers_result = fetch_research_papers(
        query,
        paper_limit
    )

    result["papers"] = papers_result.get(
        "papers",
        []
    )

    result["papers_error"] = papers_result.get(
        "error"
    )

    # --------------------------------------------------------
    # Fetch patents
    # --------------------------------------------------------

    patents_result = fetch_live_patents(
        query,
        patent_limit
    )

    result["patents"] = patents_result.get(
        "patents",
        []
    )

    result["patents_error"] = patents_result.get(
        "error"
    )

    # --------------------------------------------------------
    # Generate suggestions
    # --------------------------------------------------------

    result["suggestions"] = generate_idea_suggestions(
        understanding,
        local_results,
        patents_result,
        papers_result
    )

    return result