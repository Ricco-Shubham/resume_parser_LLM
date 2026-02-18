"""
preprocessor.py
---------------
Text cleaning and normalization for raw PDF-extracted text.
Preserves line structure for downstream section detection.
"""

import re
import unicodedata

from utils.helpers import get_logger, clean_text, split_into_lines

logger = get_logger(__name__)


# Characters to replace with standard equivalents
_UNICODE_REPLACEMENTS = {
    "\u2019": "'",   # right single quotation
    "\u2018": "'",   # left single quotation
    "\u201c": '"',   # left double quotation
    "\u201d": '"',   # right double quotation
    "\u2013": "-",   # en dash
    "\u2014": "-",   # em dash
    "\u2022": "-",   # bullet
    "\u2023": "-",   # triangular bullet
    "\u25cf": "-",   # black circle bullet
    "\u25aa": "-",   # small black square
    "\u00b7": "-",   # middle dot
    "\u2026": "...", # ellipsis
    "\xa0": " ",     # non-breaking space
    "\t": " ",       # tab → space
}


def normalize_unicode(text: str) -> str:
    """Replace fancy Unicode chars with ASCII equivalents."""
    for char, replacement in _UNICODE_REPLACEMENTS.items():
        text = text.replace(char, replacement)
    # Normalize remaining unicode (e.g., accented chars)
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", errors="ignore").decode("ascii")
    return text


def remove_noise(text: str) -> str:
    """Remove common PDF extraction artifacts."""
    # Remove page numbers (standalone digits on a line)
    text = re.sub(r"^\s*\d{1,3}\s*$", "", text, flags=re.MULTILINE)
    # Remove repeated separator lines (===, ---, ___)
    text = re.sub(r"^[\-=_*~]{3,}\s*$", "", text, flags=re.MULTILINE)
    # Remove null bytes and other control characters (keep newlines/tabs)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)
    return text


def fix_spacing(text: str) -> str:
    """Fix common spacing issues from PDF extraction."""
    # Collapse multiple spaces into one
    text = re.sub(r"[ ]{2,}", " ", text)
    # Remove trailing whitespace on each line
    text = re.sub(r"[ \t]+$", "", text, flags=re.MULTILINE)
    # Collapse 3+ blank lines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text


def preprocess(raw_text: str) -> str:
    """
    Full preprocessing pipeline.
    
    Args:
        raw_text: Raw text from PDF extraction.
    
    Returns:
        Cleaned, normalized text ready for section detection.
    """
    logger.info("Preprocessing raw text...")
    text = normalize_unicode(raw_text)
    text = remove_noise(text)
    text = fix_spacing(text)
    text = text.strip()
    logger.info(f"Preprocessing complete. Output: {len(text)} chars, "
                f"{len(split_into_lines(text))} lines")
    return text
