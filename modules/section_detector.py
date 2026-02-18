"""
section_detector.py
-------------------
Detects and segments resume sections using keyword-based heading detection.
Returns a dict mapping section names to their text content.
"""

import re
from typing import Optional

from utils.helpers import get_logger, split_into_lines

logger = get_logger(__name__)


# ── Section keyword map ────────────────────────────────────────────────────────
# Maps canonical section name → list of keyword variants to match
SECTION_KEYWORDS: dict[str, list[str]] = {
    "contact": [
        "contact", "contact information", "contact details", "personal details",
        "personal information",
    ],
    "summary": [
        "summary", "professional summary", "career summary", "objective",
        "career objective", "professional objective", "profile", "about me",
        "about", "overview",
    ],
    "experience": [
        "experience", "work experience", "professional experience",
        "employment history", "work history", "internship", "internships",
        "career history", "positions held",
    ],
    "education": [
        "education", "educational background", "academic background",
        "academic qualifications", "qualifications", "academics",
    ],
    "skills": [
        "skills", "technical skills", "core competencies", "competencies",
        "key skills", "areas of expertise", "expertise", "technologies",
        "tools", "programming languages", "languages and technologies",
    ],
    "projects": [
        "projects", "personal projects", "academic projects",
        "key projects", "notable projects", "project work",
    ],
    "certifications": [
        "certifications", "certificates", "certification", "courses",
        "online courses", "training", "professional development",
        "licenses & certifications",
    ],
    "awards": [
        "awards", "achievements", "honors", "honours",
        "awards & achievements", "accomplishments", "recognition",
    ],
    "languages": [
        "languages", "language proficiency", "languages known",
    ],
    "publications": [
        "publications", "research", "papers", "articles",
    ],
    "volunteer": [
        "volunteer", "volunteering", "community service", "extracurricular",
        "extracurricular activities", "activities",
    ],
    "references": [
        "references", "referees",
    ],
}

# Build a fast lookup: lowercase keyword → canonical name
_KEYWORD_TO_SECTION: dict[str, str] = {}
for _section, _keywords in SECTION_KEYWORDS.items():
    for _kw in _keywords:
        _KEYWORD_TO_SECTION[_kw.lower()] = _section


def _is_heading(line: str) -> Optional[str]:
    """
    Check if a line looks like a section heading.
    Returns the canonical section name if matched, else None.
    """
    stripped = line.strip()
    # Must be reasonably short (headings aren't paragraphs)
    if len(stripped) > 60:
        return None

    # Normalize: lowercase, remove punctuation at ends
    normalized = re.sub(r"[:\-_*•]+$", "", stripped).strip().lower()

    # Direct keyword match
    if normalized in _KEYWORD_TO_SECTION:
        return _KEYWORD_TO_SECTION[normalized]

    # Partial match: check if the line IS one of the keywords (with minor noise)
    for kw, section in _KEYWORD_TO_SECTION.items():
        if normalized == kw or normalized.startswith(kw + " ") or normalized.endswith(" " + kw):
            return section

    return None


def detect_sections(text: str) -> dict[str, str]:
    """
    Segment resume text into labeled sections.
    
    Args:
        text: Preprocessed resume text.
    
    Returns:
        Dict mapping canonical section name → section text content.
        Always includes a 'header' key for the top portion before any section.
    """
    logger.info("Detecting sections...")
    lines = text.splitlines()

    sections: dict[str, list[str]] = {"header": []}
    current_section = "header"
    section_order = ["header"]

    for line in lines:
        heading = _is_heading(line)
        if heading and heading != current_section:
            logger.debug(f"  Section detected: '{line.strip()}' → [{heading}]")
            current_section = heading
            if heading not in sections:
                sections[heading] = []
                section_order.append(heading)
            # Don't add the heading line itself to the content
        else:
            sections[current_section].append(line)

    # Join lines back into text blocks, strip empty sections
    result: dict[str, str] = {}
    for section in section_order:
        content = "\n".join(sections[section]).strip()
        if content:
            result[section] = content

    detected = [s for s in result if s != "header"]
    logger.info(f"Sections found: {detected}")
    return result
