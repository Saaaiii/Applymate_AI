
import re


SECTION_ALIASES = {
    "summary": [
        "summary",
        "professional summary",
        "profile",
        "career objective",
        "professional profile",
        "about me",
        "objective"
    ],
    "skills": [
        "skills",
        "technical skills",
        "core skills",
        "key skills",
        "technical expertise",
        "competencies",
        "technologies"
    ],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "work history",
        "internship",
        "internships",
        "professional background"
    ],
    "projects": [
        "projects",
        "personal projects",
        "academic projects",
        "key projects",
        "project experience"
    ],
    "education": [
        "education",
        "educational qualifications",
        "academic background",
        "academic qualifications",
        "qualifications"
    ],
    "certifications": [
        "certifications",
        "certificates",
        "licenses",
        "professional certifications"
    ]
}


def normalize_heading(line: str) -> str:
    cleaned = line.strip().lower()
    cleaned = re.sub(r"[:\-\s]+$", "", cleaned)
    cleaned = re.sub(r"^[\d.\s]+", "", cleaned)
    cleaned = re.sub(r"[^a-z\s]", "", cleaned)
    return " ".join(cleaned.split())


def identify_section(line: str):
    normalized = normalize_heading(line)

    for section, aliases in SECTION_ALIASES.items():
        if normalized in aliases:
            return section

    return None


def extract_contact(text: str) -> dict:
    email_match = re.search(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        text
    )

    phone_match = re.search(
        r"(?<!\d)(?:\+?\d{1,3}[-.\s]?)?"
        r"(?:\d{3,5}[-.\s]?)?\d{5,10}(?!\d)",
        text
    )

    urls = re.findall(
        r"https?://[^\s,]+|www\.[^\s,]+",
        text,
        re.IGNORECASE
    )

    linkedin_match = next(
        (url for url in urls if "linkedin.com" in url.lower()),
        None
    )

    github_match = next(
        (url for url in urls if "github.com" in url.lower()),
        None
    )

    return {
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0).strip() if phone_match else None,
        "linkedin": linkedin_match,
        "github": github_match,
        "other_links": urls
    }


def structure_resume(text: str) -> dict:
    sections = {
        section: []
        for section in SECTION_ALIASES
    }

    sections["other"] = []

    current_section = "other"

    for raw_line in text.splitlines():
        line = raw_line.strip()

        if not line:
            continue

        identified_section = identify_section(line)

        if identified_section:
            current_section = identified_section
            continue

        sections[current_section].append(line)

    skills = []

    for line in sections["skills"]:
        parts = re.split(r"[,;|•]", line)

        for part in parts:
            skill = part.strip(" -*\t")

            if skill and skill not in skills:
                skills.append(skill)

    return {
        "contact": extract_contact(text),
        "sections": sections,
        "skills": skills,
        "parser_notes": [
            "Rule-based resume parser.",
            "Section recognition supports common heading variations.",
            "Review extracted information before using it.",
            "Original extracted resume text is preserved separately."
        ],
        "parser_version": 2
    }
