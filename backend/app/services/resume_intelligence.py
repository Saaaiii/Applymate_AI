
import re
from datetime import datetime


EXPECTED_SECTIONS = [
    "summary",
    "skills",
    "experience",
    "projects",
    "education",
    "certifications"
]


def analyze_sections(parsed_data: dict) -> dict:
    sections = parsed_data.get("sections", {})

    if not isinstance(sections, dict):
        sections = {}

    section_analysis = {}

    for section in EXPECTED_SECTIONS:
        content = sections.get(section, [])

        if isinstance(content, list):
            cleaned_content = [
                str(item).strip()
                for item in content
                if str(item).strip()
            ]
        elif isinstance(content, str):
            cleaned_content = [
                line.strip()
                for line in content.splitlines()
                if line.strip()
            ]
        else:
            cleaned_content = []

        section_analysis[section] = {
            "present": bool(cleaned_content),
            "item_count": len(cleaned_content),
            "content": cleaned_content
        }

    present_count = sum(
        1 for section in section_analysis.values()
        if section["present"]
    )

    return {
        "sections": section_analysis,
        "present_sections": present_count,
        "missing_sections": [
            name for name, data in section_analysis.items()
            if not data["present"]
        ],
        "total_sections": len(EXPECTED_SECTIONS)
    }


def extract_experience_details(parsed_data: dict) -> dict:
    sections = parsed_data.get("sections", {})

    experience_items = sections.get("experience", [])

    if isinstance(experience_items, str):
        experience_items = experience_items.splitlines()

    experience_items = [
        str(item).strip()
        for item in experience_items
        if str(item).strip()
    ]

    duration_patterns = [
        r"\b\d+\+?\s+years?\b",
        r"\b\d+\s*-\s*\d+\s+years?\b",
        r"\b\d+\s+months?\b"
    ]

    durations = []

    for item in experience_items:
        for pattern in duration_patterns:
            matches = re.findall(pattern, item, re.IGNORECASE)
            durations.extend(matches)

    return {
        "experience_entries": experience_items,
        "entry_count": len(experience_items),
        "mentioned_durations": list(dict.fromkeys(durations)),
        "duration_note": (
            "Durations are extracted from explicit resume text. "
            "They are not independently verified."
        )
    }


def analyze_resume(parsed_data: dict) -> dict:
    section_result = analyze_sections(parsed_data)
    experience_result = extract_experience_details(parsed_data)

    return {
        "section_analysis": section_result,
        "experience_analysis": experience_result,
        "analysis_version": 1,
        "analyzed_at": datetime.utcnow().isoformat()
    }
