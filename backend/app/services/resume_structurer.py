import re


SECTION_HEADINGS = {
    "summary": [
        "summary",
        "professional summary",
        "profile",
        "career objective",
        "objective",
        "about me"
    ],
    "skills": [
        "skills",
        "technical skills",
        "core competencies",
        "key skills",
        "technical expertise"
    ],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "internship",
        "internships"
    ],
    "projects": [
        "projects",
        "personal projects",
        "academic projects",
        "key projects"
    ],
    "education": [
        "education",
        "academic background",
        "educational qualifications"
    ],
    "certifications": [
        "certifications",
        "certificates",
        "licenses and certifications"
    ]
}


def normalize_heading(line: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", line.lower()).strip()


def identify_section(line: str):
    heading = normalize_heading(line)

    for section, headings in SECTION_HEADINGS.items():
        if heading in headings:
            return section

    return None


def extract_contact(text: str) -> dict:
    email_match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )

    phone_match = re.search(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        text
    )

    links = re.findall(
        r"https?://[^\s|]+",
        text,
        flags=re.IGNORECASE
    )

    return {
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0).strip() if phone_match else None,
        "links": links
    }


def structure_resume(text: str) -> dict:
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    sections = {
        "summary": [],
        "skills": [],
        "experience": [],
        "projects": [],
        "education": [],
        "certifications": [],
        "other": []
    }

    current_section = "other"

    for line in lines:
        detected_section = identify_section(line)

        if detected_section:
            current_section = detected_section
            continue

        sections[current_section].append(line)

    # Convert skill section into individual entries.
    skills_text = "\n".join(sections["skills"])

    skills = [
        item.strip()
        for item in re.split(r"[,;|\n]", skills_text)
        if item.strip()
    ]

    return {
        "contact": extract_contact(text),
        "sections": sections,
        "skills": skills,
        "parser_notes": [
            "Sections are identified using heading-based rules.",
            "Unrecognized content is preserved under other.",
            "Extracted information should be reviewed by the user."
        ]
    }