# ============================================================
# LLM SERVICE (Groq - llama-3.3-70b-versatile)
#
# Calls Groq's OpenAI-compatible chat completions endpoint to
# generate:
#   - richer, idea-specific suggestions
#   - a step-by-step guide for building THIS patent document
#   - a short novelty assessment
#
# This is entirely optional/best-effort: if no API key is
# configured, or the request fails, every function returns an
# "error" message and the rest of the app falls back to the
# rule-based suggestions/steps already built in
# services/live_research.py and services/spec_drafter.py.
# ============================================================

import os
import json
import requests


GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"
REQUEST_TIMEOUT = 30


def get_groq_api_key():
    """
    Looks for the Groq API key in, in order:
      1. The GROQ_API_KEY environment variable
      2. A GROQ_API_KEY.txt file in the backend/ root
    Returns None if not found - callers must handle that
    gracefully rather than crashing.
    """

    env_key = os.environ.get("GROQ_API_KEY")

    if env_key:
        return env_key.strip()

    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    key_file = os.path.join(backend_dir, "GROQ_API_KEY.txt")

    if os.path.exists(key_file):
        with open(key_file, "r", encoding="utf-8") as file:
            file_key = file.read().strip()
            if file_key:
                return file_key

    return None


def call_groq(system_prompt, user_prompt, temperature=0.4, max_tokens=2000):

    api_key = get_groq_api_key()

    if not api_key:
        return {
            "error": (
                "Groq API key not configured. Set the GROQ_API_KEY "
                "environment variable, or create a GROQ_API_KEY.txt "
                "file in the backend/ folder."
            ),
            "content": None
        }

    try:
        response = requests.post(
            GROQ_API_URL,
            headers={
                "Authorization": "Bearer " + api_key,
                "Content-Type": "application/json"
            },
            json={
                "model": GROQ_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": temperature,
                "max_tokens": max_tokens
            },
            timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]

    except (requests.RequestException, KeyError, IndexError, ValueError) as error:
        return {
            "error": "Groq request failed: " + str(error),
            "content": None
        }

    return {"error": None, "content": content}


def _strip_markdown_fences(raw):

    text = raw.strip()

    if text.startswith("```"):

        text = text.strip("`")

        if text.lower().startswith("json"):
            text = text[4:]

        text = text.strip()

    return text


def generate_llm_analysis(
    text,
    understanding,
    local_results,
    live_patents,
    papers
):
    """
    Asks Groq (llama-3.3-70b-versatile) for:
      - 4-6 idea-specific suggestions
      - 6-8 step-by-step instructions for building THIS
        patent document (not generic filing steps)
      - a short novelty assessment

    Returns a dict with "error" (None on success) and, on
    success, "suggestions" (list[str]), "build_steps"
    (list[{"title", "description"}]), and
    "novelty_assessment" (str).
    """

    local_titles = [item["title"] for item in local_results[:5]]
    live_titles = [item["title"] for item in live_patents[:5]]
    paper_titles = [item["title"] for item in papers[:5]]

    system_prompt = (
        "You are a patent research assistant helping an inventor "
        "understand where their idea stands and how to build out "
        "their patent application document. Respond with STRICT "
        "JSON only - no markdown code fences, no commentary before "
        "or after - matching exactly this schema: "
        "{\"suggestions\": [string, ...], "
        "\"build_steps\": [{\"title\": string, \"description\": "
        "string}, ...], \"novelty_assessment\": string}. "
        "Provide 4 to 6 suggestions, 6 to 8 build_steps that are "
        "SPECIFIC to this exact idea (what to cover in the "
        "background section for this invention, what embodiments "
        "to describe, what the claims should emphasize for this "
        "invention specifically - not a generic 'file with the "
        "patent office' checklist), and a 2 to 4 sentence "
        "novelty_assessment."
    )

    user_prompt = (
        "Invention idea:\n" + text + "\n\n" +
        "Detected technical field: " +
        understanding.get("technical_field", "Unknown") + "\n" +
        "Detected keywords: " +
        (", ".join(understanding.get("keywords", [])) or "None") + "\n\n" +
        "Closest local prior-art patents: " +
        (", ".join(local_titles) if local_titles else "None found") + "\n" +
        "Closest live prior-art patents found online: " +
        (", ".join(live_titles) if live_titles else "None found") + "\n" +
        "Related academic papers found online: " +
        (", ".join(paper_titles) if paper_titles else "None found") + "\n\n" +
        "Based on all of the above, return the JSON described in "
        "the system prompt."
    )

    result = call_groq(system_prompt, user_prompt)

    if result["error"] or not result["content"]:
        return {
            "error": result["error"] or "Empty response from Groq.",
            "suggestions": None,
            "build_steps": None,
            "novelty_assessment": None
        }

    cleaned = _strip_markdown_fences(result["content"])

    try:
        parsed = json.loads(cleaned)

    except ValueError as error:
        return {
            "error": "Could not parse Groq response as JSON: " + str(error),
            "suggestions": None,
            "build_steps": None,
            "novelty_assessment": None
        }

    return {
        "error": None,
        "suggestions": parsed.get("suggestions"),
        "build_steps": parsed.get("build_steps"),
        "novelty_assessment": parsed.get("novelty_assessment")
    }
