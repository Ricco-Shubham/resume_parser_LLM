"""
structurer.py
-------------
Maps raw extracted entities to a validated JSON schema.
Handles missing fields gracefully and saves intermediate JSON.
"""

from pathlib import Path
from typing import Optional

from utils.helpers import get_logger, save_json, sanitize_filename, ensure_output_dir

logger = get_logger(__name__)


# ── JSON Schema ────────────────────────────────────────────────────────────────

def build_schema(raw: dict) -> dict:
    """
    Validate and structure the raw extracted data into a clean schema.
    Missing fields default to None or empty list.
    """
    def _str_or_none(val) -> Optional[str]:
        if isinstance(val, str) and val.strip():
            return val.strip()
        return None

    def _list_or_empty(val) -> list:
        if isinstance(val, list):
            return val
        return []

    structured = {
        "personal_info": {
            "name":     _str_or_none(raw.get("name")),
            "email":    _str_or_none(raw.get("email")),
            "phone":    _str_or_none(raw.get("phone")),
            "linkedin": _str_or_none(raw.get("linkedin")),
            "github":   _str_or_none(raw.get("github")),
            "location": _str_or_none(raw.get("location")),
            "other_urls": _list_or_empty(raw.get("other_urls")),
        },
        "summary":        _str_or_none(raw.get("summary")),
        "experience":     _list_or_empty(raw.get("experience")),
        "education":      _list_or_empty(raw.get("education")),
        "skills":         _list_or_empty(raw.get("skills")),
        "projects":       _list_or_empty(raw.get("projects")),
        "certifications": _list_or_empty(raw.get("certifications")),
        "awards":         _list_or_empty(raw.get("awards")),
        "languages":      _list_or_empty(raw.get("languages")),
    }

    logger.info("Schema built successfully.")
    return structured


def structure_and_save(raw: dict, output_dir: str | Path = "output") -> tuple[dict, Path]:
    """
    Build schema, save JSON, and return (structured_data, json_path).
    
    Args:
        raw: Raw dict from entity_extractor.extract_all()
        output_dir: Directory to save the JSON file.
    
    Returns:
        Tuple of (structured dict, path to saved JSON file)
    """
    structured = build_schema(raw)
    output_dir = ensure_output_dir(output_dir)

    name = structured["personal_info"]["name"] or "resume"
    filename = f"parsed_{sanitize_filename(name)}.json"
    json_path = output_dir / filename

    save_json(structured, json_path)
    logger.info(f"Structured JSON saved: {json_path}")
    return structured, json_path
