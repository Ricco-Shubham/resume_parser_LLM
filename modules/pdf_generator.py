"""
pdf_generator.py
----------------
Generates a clean, professional output PDF from structured resume data.
Uses ReportLab Platypus for layout and typography.
"""

from pathlib import Path
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate,
    Paragraph, Spacer, HRFlowable, ListFlowable, ListItem,
    KeepTogether,
)

from utils.helpers import get_logger, sanitize_filename, ensure_output_dir

logger = get_logger(__name__)

# ── Color palette ──────────────────────────────────────────────────────────────
PRIMARY   = colors.HexColor("#1a3c5e")   # dark navy
ACCENT    = colors.HexColor("#2980b9")   # blue
LIGHT_BG  = colors.HexColor("#f0f4f8")  # light grey-blue
TEXT      = colors.HexColor("#2c3e50")   # dark grey
MUTED     = colors.HexColor("#7f8c8d")   # muted grey
WHITE     = colors.white


def _build_styles() -> dict:
    """Build and return a dict of named paragraph styles."""
    base = getSampleStyleSheet()

    styles = {
        "name": ParagraphStyle(
            "name",
            fontName="Helvetica-Bold",
            fontSize=22,
            textColor=PRIMARY,
            alignment=TA_CENTER,
            spaceAfter=2,
        ),
        "contact_line": ParagraphStyle(
            "contact_line",
            fontName="Helvetica",
            fontSize=9,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "section_heading": ParagraphStyle(
            "section_heading",
            fontName="Helvetica-Bold",
            fontSize=12,
            textColor=PRIMARY,
            spaceBefore=10,
            spaceAfter=2,
            borderPad=0,
        ),
        "body": ParagraphStyle(
            "body",
            fontName="Helvetica",
            fontSize=9.5,
            textColor=TEXT,
            leading=14,
            alignment=TA_JUSTIFY,
            spaceAfter=3,
        ),
        "bold_body": ParagraphStyle(
            "bold_body",
            fontName="Helvetica-Bold",
            fontSize=9.5,
            textColor=TEXT,
            leading=14,
            spaceAfter=1,
        ),
        "muted": ParagraphStyle(
            "muted",
            fontName="Helvetica-Oblique",
            fontSize=9,
            textColor=MUTED,
            leading=12,
            spaceAfter=2,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            fontName="Helvetica",
            fontSize=9,
            textColor=TEXT,
            leading=13,
            leftIndent=12,
            spaceAfter=1,
        ),
    }
    return styles


def _divider(color=ACCENT, thickness=0.8, width="100%") -> HRFlowable:
    return HRFlowable(
        width=width, thickness=thickness,
        color=color, spaceAfter=4, spaceBefore=2,
    )


def _section_header(title: str, styles: dict) -> list:
    """Return flowables for a section header with divider."""
    return [
        Paragraph(title.upper(), styles["section_heading"]),
        _divider(),
    ]


def _bullet_list(items: list[str], styles: dict) -> list:
    """Return a list of bullet Paragraph flowables."""
    return [Paragraph(f"• {item}", styles["bullet"]) for item in items if item]


def _build_story(data: dict, styles: dict) -> list:
    """Build the full list of ReportLab flowables from structured data."""
    story = []
    info = data.get("personal_info", {})

    # ── Header: Name ──────────────────────────────────────────────────────────
    name = info.get("name") or "Resume"
    story.append(Paragraph(name, styles["name"]))

    # ── Contact line ──────────────────────────────────────────────────────────
    contact_parts = []
    if info.get("email"):
        contact_parts.append(info["email"])
    if info.get("phone"):
        contact_parts.append(info["phone"])
    if info.get("location"):
        contact_parts.append(info["location"])
    if info.get("linkedin"):
        contact_parts.append(info["linkedin"])
    if info.get("github"):
        contact_parts.append(info["github"])
    if contact_parts:
        story.append(Paragraph(" | ".join(contact_parts), styles["contact_line"]))

    story.append(_divider(color=PRIMARY, thickness=1.5))
    story.append(Spacer(1, 4))

    # ── Summary ───────────────────────────────────────────────────────────────
    if data.get("summary"):
        story += _section_header("Professional Summary", styles)
        story.append(Paragraph(data["summary"], styles["body"]))
        story.append(Spacer(1, 4))

    # ── Experience ────────────────────────────────────────────────────────────
    if data.get("experience"):
        story += _section_header("Work Experience", styles)
        for exp in data["experience"]:
            role = exp.get("role", "")
            company = exp.get("company", "")
            duration = exp.get("duration", "")
            header_text = f"<b>{role}</b>" if role else ""
            if company:
                header_text += f" — {company}" if header_text else company
            if header_text:
                story.append(Paragraph(header_text, styles["bold_body"]))
            if duration:
                story.append(Paragraph(duration, styles["muted"]))
            responsibilities = exp.get("responsibilities", [])
            if responsibilities:
                story += _bullet_list(responsibilities, styles)
            story.append(Spacer(1, 5))

    # ── Education ─────────────────────────────────────────────────────────────
    if data.get("education"):
        story += _section_header("Education", styles)
        for edu in data["education"]:
            degree = edu.get("degree", "")
            institution = edu.get("institution", "")
            year = edu.get("year", "")
            grade = edu.get("grade", "")
            if degree:
                story.append(Paragraph(f"<b>{degree}</b>", styles["bold_body"]))
            meta_parts = []
            if institution:
                meta_parts.append(institution)
            if year:
                meta_parts.append(year)
            if grade:
                meta_parts.append(grade)
            if meta_parts:
                story.append(Paragraph(" | ".join(meta_parts), styles["muted"]))
            story.append(Spacer(1, 4))

    # ── Skills ────────────────────────────────────────────────────────────────
    if data.get("skills"):
        story += _section_header("Skills", styles)
        skills_text = " • ".join(s.title() for s in data["skills"])
        story.append(Paragraph(skills_text, styles["body"]))
        story.append(Spacer(1, 4))

    # ── Projects ──────────────────────────────────────────────────────────────
    if data.get("projects"):
        story += _section_header("Projects", styles)
        for proj in data["projects"]:
            title = proj.get("title", "")
            desc = proj.get("description", "")
            tech = proj.get("tech_stack", [])
            if title:
                story.append(Paragraph(f"<b>{title}</b>", styles["bold_body"]))
            if desc:
                story.append(Paragraph(desc, styles["body"]))
            if tech:
                story.append(Paragraph(
                    f"<i>Tech Stack: {', '.join(tech)}</i>", styles["muted"]
                ))
            story.append(Spacer(1, 4))

    # ── Certifications ────────────────────────────────────────────────────────
    if data.get("certifications"):
        story += _section_header("Certifications & Courses", styles)
        story += _bullet_list(data["certifications"], styles)
        story.append(Spacer(1, 4))

    # ── Awards ────────────────────────────────────────────────────────────────
    if data.get("awards"):
        story += _section_header("Awards & Achievements", styles)
        story += _bullet_list(data["awards"], styles)
        story.append(Spacer(1, 4))

    # ── Languages ─────────────────────────────────────────────────────────────
    if data.get("languages"):
        story += _section_header("Languages", styles)
        story.append(Paragraph(", ".join(data["languages"]), styles["body"]))

    return story


def generate_pdf(data: dict, output_dir: str | Path = "output") -> Path:
    """
    Generate a formatted PDF from structured resume data.
    
    Args:
        data: Structured dict from structurer.build_schema()
        output_dir: Directory to save the output PDF.
    
    Returns:
        Path to the generated PDF file.
    """
    output_dir = ensure_output_dir(output_dir)
    name = data.get("personal_info", {}).get("name") or "resume"
    filename = f"parsed_{sanitize_filename(name)}.pdf"
    pdf_path = output_dir / filename

    logger.info(f"Generating PDF: {pdf_path}")

    # Page setup
    margin = 1.8 * cm
    doc = BaseDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
    )

    frame = Frame(
        doc.leftMargin, doc.bottomMargin,
        doc.width, doc.height,
        id="main",
    )
    doc.addPageTemplates([PageTemplate(id="main", frames=frame)])

    styles = _build_styles()
    story = _build_story(data, styles)

    doc.build(story)
    logger.info(f"PDF generated successfully: {pdf_path}")
    return pdf_path
