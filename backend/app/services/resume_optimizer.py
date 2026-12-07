
import json
import urllib.error
import urllib.request


OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
OLLAMA_MODEL = "llama3.2:3b"


def normalize_text(text: str) -> str:
    return " ".join(str(text).lower().split())


def validate_suggestions(suggestions: list, resume_text: str) -> list:
    verified = []
    normalized_resume = normalize_text(resume_text)

    for suggestion in suggestions:
        if not isinstance(suggestion, dict):
            continue

        required_fields = [
            "section",
            "original_text",
            "suggested_text",
            "reason",
            "source_evidence"
        ]

        if not all(
            isinstance(suggestion.get(field), str)
            and suggestion[field].strip()
            for field in required_fields
        ):
            continue

        evidence = normalize_text(suggestion["source_evidence"])
        original = normalize_text(suggestion["original_text"])

        if not evidence or evidence not in normalized_resume:
            continue

        if not original or original not in normalized_resume:
            continue

        suggestion["review_status"] = "pending"
        suggestion["evidence_verified"] = True

        verified.append(suggestion)

    return verified


def generate_optimization(
    resume_text: str,
    parsed_data: dict,
    job_data: dict,
    match_data: dict
) -> dict:

    prompt = f"""
You are a professional resume optimization assistant.

Your task is to suggest improvements to an existing resume
for a specific job description.

STRICT FACT-PRESERVATION RULES:

1. Never invent skills, experience, projects, achievements,
   qualifications, certifications or employment details.
2. Never invent numbers, percentages or business results.
3. Never claim that the candidate used a technology unless
   it is explicitly supported by the resume.
4. Improve wording without changing the underlying facts.
5. Do not add missing job skills to the candidate's resume.
6. Missing skills may only be reported as gaps.
7. Every suggestion must include an exact source excerpt
   copied from the original resume.
8. If no safe improvement exists, return an empty suggestions list.
9. All suggestions require human review.

Return valid JSON only, using this structure:

{{
    "summary": "Brief optimization summary",
    "suggestions": [
        {{
            "section": "Projects",
            "original_text": "Original resume sentence",
            "suggested_text": "Improved sentence",
            "reason": "Why this improvement helps",
            "source_evidence": "Exact excerpt from original resume"
        }}
    ],
    "ats_recommendations": [
        "Recommendation without inventing candidate qualifications"
    ],
    "warnings": []
}}

ORIGINAL RESUME TEXT:
{resume_text}

STRUCTURED RESUME DATA:
{json.dumps(parsed_data, ensure_ascii=False)}

JOB ANALYSIS:
{json.dumps(job_data, ensure_ascii=False)}

RESUME MATCH ANALYSIS:
{json.dumps(match_data, ensure_ascii=False)}
"""

    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "format": "json",
        "stream": False,
        "options": {
            "temperature": 0.2
        }
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.loads(response.read().decode("utf-8"))

        content = result.get("message", {}).get("content", "")
        optimization = json.loads(content)

    except urllib.error.URLError as error:
        raise RuntimeError(
            f"Could not connect to Ollama: {error}"
        ) from error

    except (json.JSONDecodeError, KeyError, TypeError) as error:
        raise RuntimeError(
            "Ollama returned an invalid optimization response."
        ) from error

    suggestions = optimization.get("suggestions", [])

    if not isinstance(suggestions, list):
        suggestions = []

    optimization["suggestions"] = validate_suggestions(
        suggestions,
        resume_text
    )

    optimization["rejected_suggestions_count"] = (
        len(suggestions) - len(optimization["suggestions"])
    )

    optimization["model"] = OLLAMA_MODEL
    optimization["optimization_version"] = 1

    return optimization
