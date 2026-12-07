
SKILL_ALIASES = {
    "reactjs": "react",
    "react.js": "react",
    "nodejs": "node.js",
    "node": "node.js",
    "js": "javascript",
    "ts": "typescript",
    "restful api": "rest api",
    "restful apis": "rest api",
    "postgres": "postgresql",
    "mongo": "mongodb",
    "ml": "machine learning",
    "ai": "artificial intelligence",
}

RELATED_SKILLS = {
    "react": ["javascript", "html", "css"],
    "angular": ["javascript", "typescript", "html", "css"],
    "vue.js": ["javascript", "html", "css"],
    "node.js": ["javascript", "typescript"],
    "django": ["python"],
    "flask": ["python"],
    "fastapi": ["python"],
    "postgresql": ["sql"],
    "mysql": ["sql"],
    "machine learning": ["python", "data analysis"],
    "tensorflow": ["python", "machine learning"],
    "pytorch": ["python", "machine learning"],
}


def normalize_skill(skill: str) -> str:
    normalized = " ".join(skill.lower().strip().split())
    return SKILL_ALIASES.get(normalized, normalized)


def find_skill_evidence(skill: str, parsed_data: dict) -> list[dict]:
    evidence = []
    normalized_target = normalize_skill(skill)

    sections = parsed_data.get("sections", {})

    if not isinstance(sections, dict):
        sections = {}

    for section_name, section_content in sections.items():
        if isinstance(section_content, list):
            content = "\n".join(str(item) for item in section_content)
        else:
            content = str(section_content or "")

        for line in content.splitlines():
            cleaned_line = line.strip()

            if not cleaned_line:
                continue

            words = [
                word for word in cleaned_line.replace(",", " ").split()
            ]

            if any(
                normalize_skill(word.strip(".,;:()[]{}"))
                == normalized_target
                for word in words
            ) or normalized_target in [
                normalize_skill(cleaned_line)
            ]:
                evidence.append({
                    "section": section_name,
                    "text": cleaned_line,
                    "evidence_type": "direct"
                })

    resume_skills = parsed_data.get("skills", [])

    for resume_skill in resume_skills:
        if normalize_skill(resume_skill) == normalized_target:
            item = {
                "section": "skills",
                "text": resume_skill,
                "evidence_type": "direct"
            }

            if item not in evidence:
                evidence.append(item)

    return evidence


def compare_skills(parsed_data: dict, job_skills: list[str]) -> dict:
    resume_skills = parsed_data.get("skills", [])

    normalized_resume = {
        normalize_skill(skill)
        for skill in resume_skills
    }

    matched = []
    partial = []
    missing = []

    for skill in job_skills:
        normalized = normalize_skill(skill)
        evidence = find_skill_evidence(skill, parsed_data)

        if normalized in normalized_resume:
            matched.append({
                "skill": skill,
                "match_type": (
                    "exact"
                    if any(
                        skill.lower().strip() == item.lower().strip()
                        for item in resume_skills
                    )
                    else "alias"
                ),
                "evidence": evidence
            })

        else:
            related_evidence = []

            for related_skill in RELATED_SKILLS.get(normalized, []):
                related_evidence.extend(
                    find_skill_evidence(related_skill, parsed_data)
                )

            if related_evidence:
                partial.append({
                    "skill": skill,
                    "match_type": "partial",
                    "evidence": related_evidence
                })
            else:
                missing.append({
                    "skill": skill,
                    "match_type": "missing",
                    "evidence": []
                })

    total = len(job_skills)
    matched_count = len(matched)
    partial_count = len(partial)

    return {
        "matched": matched,
        "partial": partial,
        "missing": missing,
        "total": total,
        "matched_count": matched_count,
        "partial_count": partial_count,
        "missing_count": len(missing),
        "match_percentage": round(
            (
                matched_count + partial_count * 0.5
            ) / total * 100,
            2
        ) if total else 0
    }


def calculate_match(resume_data: dict, job_data: dict) -> dict:
    required_skills = job_data.get("required_skills", [])
    preferred_skills = job_data.get("preferred_skills", [])

    required_result = compare_skills(resume_data, required_skills)
    preferred_result = compare_skills(resume_data, preferred_skills)

    overall_score = round(
        (
            required_result["match_percentage"] * 0.8
            + preferred_result["match_percentage"] * 0.2
        ) if preferred_skills
        else required_result["match_percentage"],
        2
    )

    return {
        "overall_match_percentage": overall_score,
        "required_skills": required_result,
        "preferred_skills": preferred_result,
        "matching_version": 4
    }
