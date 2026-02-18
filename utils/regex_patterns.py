"""
regex_patterns.py
-----------------
Compiled regex patterns for extracting contact information from resumes.
"""

import re

# ── Email ──────────────────────────────────────────────────────────────────────
EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    re.IGNORECASE,
)

# ── Phone ──────────────────────────────────────────────────────────────────────
# Matches Indian (+91) and international formats
PHONE_PATTERN = re.compile(
    r"(?:\+?\d{1,3}[\s\-.]?)?"          # optional country code
    r"(?:\(?\d{2,4}\)?[\s\-.]?)?"       # optional area code
    r"\d{3,5}"                           # first block
    r"[\s\-.]?"
    r"\d{3,5}"                           # second block
    r"(?:[\s\-.]?\d{1,4})?",            # optional extension
    re.VERBOSE,
)

# ── LinkedIn ───────────────────────────────────────────────────────────────────
LINKEDIN_PATTERN = re.compile(
    r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w\-]+/?",
    re.IGNORECASE,
)

# ── GitHub ─────────────────────────────────────────────────────────────────────
GITHUB_PATTERN = re.compile(
    r"(?:https?://)?(?:www\.)?github\.com/[\w\-]+/?",
    re.IGNORECASE,
)

# ── Generic URL ────────────────────────────────────────────────────────────────
URL_PATTERN = re.compile(
    r"https?://[^\s<>\"']+|www\.[^\s<>\"']+",
    re.IGNORECASE,
)

# ── Date ranges (for experience/education duration) ────────────────────────────
DATE_RANGE_PATTERN = re.compile(
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)?"
    r"\.?\s*\d{4}"
    r"\s*[-–—to]+\s*"
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?|Present|Current|Now)"
    r"\.?\s*\d{0,4}",
    re.IGNORECASE,
)

# ── Standalone year ────────────────────────────────────────────────────────────
YEAR_PATTERN = re.compile(r"\b(19|20)\d{2}\b")

# ── CGPA / GPA / Percentage ────────────────────────────────────────────────────
CGPA_PATTERN = re.compile(
    r"(?:CGPA|GPA|Grade|Score|Percentage|%)\s*[:\-]?\s*(\d+\.?\d*)\s*(?:/\s*\d+\.?\d*)?",
    re.IGNORECASE,
)
