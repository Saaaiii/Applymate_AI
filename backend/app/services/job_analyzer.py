
import re


SKILL_KEYWORDS = [
    "Python", "Java", "JavaScript", "TypeScript",
    "C++", "C", "React", "Angular", "Vue.js",
    "Node.js", "Django", "Flask", "FastAPI",
    "HTML", "CSS", "SQL", "PostgreSQL", "MySQL",
    "MongoDB", "REST API", "Git", "Docker",
    "AWS", "Azure", "Linux", "Machine Learning",
    "Artificial Intelligence", "Data Analysis",
    "Pandas", "NumPy", "TensorFlow", "PyTorch",
    "Communication", "Problem Solving", "Teamwork"
]


def find_skills(text: str) -> list[str]:
    found_skills = []

    for skill in SKILL_KEYWORDS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text, re.IGNORECASE):
            found_skills.append(skill)

    return found_skills


def classify_skills(text: str) -> dict:
    required_skills = []
    preferred_skills = []

    preferred_headings = [
        "preferred skills",
        "preferred qualifications",
        "nice to have",
        "good to have",
        "bonus skills",
        "optional skills"
    ]

    required_headings = [
        "required skills",
        "required qualifications",
        "must have",
        "minimum requirements",
        "essential skills"
    ]

    preferred_keywords = [
        "preferred",
        "nice to have",
        "good to have",
        "bonus",
        "optional",
        "desirable",
        "advantage"
    ]

    preferred_section = False

    for line in text.splitlines():
        cleaned_line = line.strip()

        if not cleaned_line:
            continue

        lower_line = cleaned_line.lower()

        if any(keyword in lower_line for keyword in preferred_headings):
            preferred_section = True

        elif any(keyword in lower_line for keyword in required_headings):
            preferred_section = False

        line_skills = find_skills(cleaned_line)

        is_preferred = (
            preferred_section
            or any(keyword in lower_line for keyword in preferred_keywords)
        )

        for skill in line_skills:
            if is_preferred:
                if skill not in preferred_skills:
                    preferred_skills.append(skill)
            else:
                if skill not in required_skills:
                    required_skills.append(skill)

    required_skills = [
        skill for skill in required_skills
        if skill not in preferred_skills
    ]

    return {
        "required_skills": required_skills,
        "preferred_skills": preferred_skills
    }


def extract_responsibilities(text: str) -> list[str]:
    responsibilities = []
    responsibility_section = False

    for line in text.splitlines():
        cleaned = line.strip()

        if not cleaned:
            continue

        lower_line = cleaned.lower()

        if any(word in lower_line for word in [
            "responsibilities",
            "what you will do",
            "key duties",
            "roles and responsibilities"
        ]):
            responsibility_section = True
            continue

        if any(word in lower_line for word in [
            "requirements",
            "qualifications",
            "skills",
            "education",
            "experience",
            "preferred"
        ]):
            responsibility_section = False

        if responsibility_section:
            cleaned = cleaned.lstrip("•-* ").strip()

            if len(cleaned) > 10:
                responsibilities.append(cleaned)

    return responsibilities


def extract_education(text: str) -> list[str]:
    patterns = [
        r"bachelor(?:'s)?(?: degree)?[^.\n]*",
        r"master(?:'s)?(?: degree)?[^.\n]*",
        r"B\.?Tech[^.\n]*",
        r"M\.?Tech[^.\n]*",
        r"degree in [^.\n]*",
        r"diploma in [^.\n]*"
    ]

    found = []

    for pattern in patterns:
        found.extend(re.findall(pattern, text, re.IGNORECASE))

    return list(dict.fromkeys(item.strip() for item in found))


def extract_experience(text: str) -> list[str]:
    patterns = [
        r"\b\d+\+?\s*(?:to|-)\s*\d+\s+years?\s+of\s+experience\b",
        r"\b\d+\+?\s+years?\s+of\s+experience\b",
        r"\b(?:fresher|entry.level|no experience required)\b"
    ]

    found = []

    for pattern in patterns:
        found.extend(re.findall(pattern, text, re.IGNORECASE))

    return list(dict.fromkeys(item.strip() for item in found))


def analyze_job_description(text: str) -> dict:
    skill_categories = classify_skills(text)

    return {
        "required_skills": skill_categories["required_skills"],
        "preferred_skills": skill_categories["preferred_skills"],
        "responsibilities": extract_responsibilities(text),
        "education_requirements": extract_education(text),
        "experience_requirements": extract_experience(text),
        "parser_type": "rule_based",
        "parser_version": 2
    }
