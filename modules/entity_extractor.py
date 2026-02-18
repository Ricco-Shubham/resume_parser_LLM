"""
entity_extractor.py
-------------------
NLP-based entity extraction from segmented resume sections.
Uses: spaCy (NER for names/orgs), regex (email/phone/URLs), rule-based parsing.
"""

import re
from typing import Optional

import spacy

from utils.helpers import get_logger, split_into_lines
from utils.regex_patterns import (
    EMAIL_PATTERN, PHONE_PATTERN, LINKEDIN_PATTERN,
    GITHUB_PATTERN, URL_PATTERN, DATE_RANGE_PATTERN,
    YEAR_PATTERN, CGPA_PATTERN,
)

logger = get_logger(__name__)

# ── Load spaCy model ───────────────────────────────────────────────────────────
_NLP = None

def _get_nlp():
    global _NLP
    if _NLP is None:
        try:
            _NLP = spacy.load("en_core_web_sm")
            logger.info("spaCy model 'en_core_web_sm' loaded")
        except OSError:
            logger.error(
                "spaCy model not found. Run: python -m spacy download en_core_web_sm"
            )
            raise
    return _NLP


# ── Skills vocabulary ──────────────────────────────────────────────────────────
SKILLS_VOCAB = {
    # Programming languages
    "python", "java", "javascript", "typescript", "c", "c++", "c#", "go",
    "rust", "ruby", "php", "swift", "kotlin", "scala", "r", "matlab",
    "perl", "shell", "bash", "powershell",
    # Web
    "html", "css", "react", "angular", "vue", "node.js", "nodejs", "express",
    "django", "flask", "fastapi", "spring", "asp.net", "next.js", "nextjs",
    "tailwind", "bootstrap", "jquery", "graphql", "rest", "restful", "api",
    # Data / ML / AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
    "sklearn", "pandas", "numpy", "matplotlib", "seaborn", "opencv",
    "huggingface", "transformers", "bert", "gpt", "llm",
    # Databases
    "sql", "mysql", "postgresql", "mongodb", "redis", "sqlite", "oracle",
    "cassandra", "elasticsearch", "firebase", "dynamodb",
    # Cloud / DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
    "jenkins", "ci/cd", "github actions", "terraform", "ansible",
    "linux", "unix", "git", "github", "gitlab", "bitbucket",
    # Other tools
    "excel", "tableau", "power bi", "jira", "confluence", "figma",
    "postman", "swagger", "hadoop", "spark", "kafka", "airflow",
}


def extract_name(header_text: str, sections: dict) -> Optional[str]:
    """Extract candidate name using spaCy NER from the header section."""
    nlp = _get_nlp()
    # Use header or first ~300 chars of full text
    text_to_check = header_text[:300] if header_text else ""
    doc = nlp(text_to_check)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            name = ent.text.strip()
            # Filter out very short or very long names
            if 2 <= len(name.split()) <= 5 and len(name) > 3:
                logger.debug(f"Name found via NER: {name}")
                return name

    # Fallback: first non-empty line of header (often the name)
    lines = split_into_lines(header_text)
    if lines:
        first_line = lines[0].strip()
        # Likely a name if it's 2-4 words, all title-case, no special chars
        words = first_line.split()
        if (2 <= len(words) <= 5 and
                all(w[0].isupper() for w in words if w) and
                not any(c in first_line for c in "@:/\\0123456789")):
            logger.debug(f"Name found via heuristic: {first_line}")
            return first_line

    return None


def extract_email(text: str) -> Optional[str]:
    """Extract first email address found in text."""
    match = EMAIL_PATTERN.search(text)
    return match.group(0).lower() if match else None


def extract_phone(text: str) -> Optional[str]:
    """Extract first phone number found in text."""
    # Use a stricter pattern for phone: at least 10 digits
    phone_strict = re.compile(
        r"(?:\+?\d{1,3}[\s\-.]?)?\(?\d{3,5}\)?[\s\-.]?\d{3,5}[\s\-.]?\d{2,5}"
    )
    match = phone_strict.search(text)
    if match:
        phone = re.sub(r"[^\d+\-() ]", "", match.group(0)).strip()
        if len(re.sub(r"\D", "", phone)) >= 10:
            return phone
    return None


def extract_urls(text: str) -> dict[str, Optional[str]]:
    """Extract LinkedIn, GitHub, and other URLs."""
    linkedin = LINKEDIN_PATTERN.search(text)
    github = GITHUB_PATTERN.search(text)
    all_urls = URL_PATTERN.findall(text)
    other_urls = [
        u for u in all_urls
        if "linkedin" not in u.lower() and "github" not in u.lower()
    ]
    return {
        "linkedin": linkedin.group(0) if linkedin else None,
        "github": github.group(0) if github else None,
        "other_urls": other_urls[:3],  # cap at 3
    }


def extract_skills(skills_text: str, full_text: str = "") -> list[str]:
    """Extract skills by matching against the skills vocabulary."""
    search_text = (skills_text + " " + full_text).lower()
    found = set()
    for skill in SKILLS_VOCAB:
        # Word-boundary aware matching
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, search_text):
            found.add(skill)
    # Also extract comma/pipe/bullet separated items from skills section
    if skills_text:
        delimiters = re.split(r"[,|•\n\-/]", skills_text)
        for item in delimiters:
            item = item.strip().lower()
            if 2 <= len(item) <= 40 and item in SKILLS_VOCAB:
                found.add(item)
    result = sorted(found)
    logger.debug(f"Skills extracted: {result}")
    return result


def extract_experience(experience_text: str) -> list[dict]:
    """
    Parse work experience entries.
    Each entry: {company, role, duration, responsibilities}
    """
    if not experience_text:
        return []

    entries = []
    lines = split_into_lines(experience_text)
    nlp = _get_nlp()

    current_entry: dict = {}
    responsibilities: list[str] = []

    for line in lines:
        # Check for date range → likely a job header line
        date_match = DATE_RANGE_PATTERN.search(line)
        if date_match:
            # Save previous entry
            if current_entry:
                current_entry["responsibilities"] = responsibilities
                entries.append(current_entry)
                responsibilities = []
            current_entry = {"duration": date_match.group(0).strip()}
            # Extract org/role from the same line (minus the date)
            remainder = line[:date_match.start()] + line[date_match.end():]
            remainder = remainder.strip(" |-–—,")
            doc = nlp(remainder)
            orgs = [e.text for e in doc.ents if e.label_ == "ORG"]
            current_entry["company"] = orgs[0] if orgs else remainder.split("|")[0].strip()
            parts = remainder.split("|")
            current_entry["role"] = parts[1].strip() if len(parts) > 1 else ""
        elif line.startswith(("-", "•", "*", "·", "◦")) or (
            current_entry and not any(c.isupper() for c in line[:3])
        ):
            # Bullet point → responsibility
            clean = re.sub(r"^[-•*·◦]\s*", "", line).strip()
            if clean:
                responsibilities.append(clean)
        elif current_entry and not current_entry.get("role") and line:
            # Likely the role title on its own line
            current_entry["role"] = line.strip()

    # Save last entry
    if current_entry:
        current_entry["responsibilities"] = responsibilities
        entries.append(current_entry)

    logger.debug(f"Experience entries found: {len(entries)}")
    return entries


def extract_education(education_text: str) -> list[dict]:
    """
    Parse education entries.
    Each entry: {degree, institution, year, grade}
    """
    if not education_text:
        return []

    entries = []
    lines = split_into_lines(education_text)
    nlp = _get_nlp()

    degree_keywords = re.compile(
        r"\b(B\.?Tech|M\.?Tech|B\.?E|M\.?E|B\.?Sc|M\.?Sc|B\.?A|M\.?A|"
        r"MBA|MCA|BCA|Ph\.?D|Bachelor|Master|Diploma|HSC|SSC|12th|10th|"
        r"B\.?Com|M\.?Com|LLB|MBBS)\b",
        re.IGNORECASE,
    )

    current_entry: dict = {}
    for line in lines:
        degree_match = degree_keywords.search(line)
        year_match = YEAR_PATTERN.search(line)
        cgpa_match = CGPA_PATTERN.search(line)

        if degree_match:
            if current_entry:
                entries.append(current_entry)
            current_entry = {"degree": line.strip()}
            doc = nlp(line)
            orgs = [e.text for e in doc.ents if e.label_ == "ORG"]
            if orgs:
                current_entry["institution"] = orgs[0]
        elif year_match and current_entry:
            current_entry["year"] = year_match.group(0)
        elif cgpa_match and current_entry:
            current_entry["grade"] = cgpa_match.group(0).strip()
        elif current_entry and not current_entry.get("institution") and line:
            current_entry["institution"] = line.strip()

    if current_entry:
        entries.append(current_entry)

    logger.debug(f"Education entries found: {len(entries)}")
    return entries


def extract_projects(projects_text: str) -> list[dict]:
    """
    Parse project entries.
    Each entry: {title, description, tech_stack}
    """
    if not projects_text:
        return []

    entries = []
    lines = split_into_lines(projects_text)
    current_entry: dict = {}
    desc_lines: list[str] = []

    tech_pattern = re.compile(
        r"(?:Tech(?:nologies)?|Stack|Tools?|Built with|Using|Technologies used)\s*[:\-]\s*(.+)",
        re.IGNORECASE,
    )

    for line in lines:
        tech_match = tech_pattern.search(line)
        if tech_match:
            if current_entry:
                current_entry["description"] = " ".join(desc_lines)
                current_entry["tech_stack"] = [
                    t.strip() for t in re.split(r"[,|/]", tech_match.group(1))
                ]
                entries.append(current_entry)
                current_entry = {}
                desc_lines = []
        elif line.startswith(("-", "•", "*")):
            clean = re.sub(r"^[-•*]\s*", "", line).strip()
            desc_lines.append(clean)
        elif line and not current_entry.get("title"):
            if current_entry:
                current_entry["description"] = " ".join(desc_lines)
                entries.append(current_entry)
                desc_lines = []
            current_entry = {"title": line.strip(), "tech_stack": []}
        else:
            desc_lines.append(line)

    if current_entry:
        current_entry["description"] = " ".join(desc_lines)
        entries.append(current_entry)

    logger.debug(f"Project entries found: {len(entries)}")
    return entries


def extract_certifications(cert_text: str) -> list[str]:
    """Extract certifications as a list of strings."""
    if not cert_text:
        return []
    lines = split_into_lines(cert_text)
    certs = []
    for line in lines:
        clean = re.sub(r"^[-•*·◦]\s*", "", line).strip()
        if clean and len(clean) > 5:
            certs.append(clean)
    return certs


def extract_awards(awards_text: str) -> list[str]:
    """Extract awards/achievements as a list of strings."""
    return extract_certifications(awards_text)  # same logic


def extract_languages(lang_text: str) -> list[str]:
    """Extract spoken languages from the languages section."""
    if not lang_text:
        return []
    items = re.split(r"[,|\n•\-]", lang_text)
    langs = []
    for item in items:
        clean = item.strip()
        # Filter: likely a language if 2-20 chars, no digits
        if 2 <= len(clean) <= 20 and not re.search(r"\d", clean):
            langs.append(clean)
    return langs


def extract_summary(summary_text: str) -> str:
    """Return cleaned summary/objective text."""
    return summary_text.strip() if summary_text else ""


def extract_all(sections: dict[str, str]) -> dict:
    """
    Run all extractors on the segmented sections.
    
    Args:
        sections: Dict from section_detector.detect_sections()
    
    Returns:
        Dict with all extracted fields.
    """
    logger.info("Running entity extraction...")
    full_text = " ".join(sections.values())
    header = sections.get("header", "")

    result = {
        "name": extract_name(header, sections),
        "email": extract_email(full_text),
        "phone": extract_phone(full_text),
        **extract_urls(full_text),
        "location": None,  # TODO: can add GPE NER extraction
        "summary": extract_summary(sections.get("summary", "")),
        "experience": extract_experience(sections.get("experience", "")),
        "education": extract_education(sections.get("education", "")),
        "skills": extract_skills(sections.get("skills", ""), full_text),
        "projects": extract_projects(sections.get("projects", "")),
        "certifications": extract_certifications(sections.get("certifications", "")),
        "awards": extract_awards(sections.get("awards", "")),
        "languages": extract_languages(sections.get("languages", "")),
    }

    logger.info("Entity extraction complete.")
    return result
