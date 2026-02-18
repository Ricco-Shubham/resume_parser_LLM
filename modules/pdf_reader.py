"""
pdf_reader.py
-------------
PDF text extraction module.
Primary: pdfplumber (text-based PDFs)
Fallback: pytesseract + pdf2image (scanned/image PDFs)
"""

import io
from pathlib import Path
from typing import Optional

from utils.helpers import get_logger

logger = get_logger(__name__)


def extract_text_pdfplumber(pdf_path: str | Path) -> Optional[str]:
    """
    Extract text from a PDF using pdfplumber.
    Returns None if extraction fails or yields empty text.
    """
    try:
        import pdfplumber

        logger.info(f"Extracting text with pdfplumber: {pdf_path}")
        pages_text = []
        with pdfplumber.open(pdf_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    pages_text.append(text)
                    logger.debug(f"  Page {i+1}: {len(text)} chars extracted")
                else:
                    logger.debug(f"  Page {i+1}: no text found")

        full_text = "\n".join(pages_text)
        if full_text.strip():
            logger.info(f"pdfplumber extracted {len(full_text)} chars total")
            return full_text
        return None

    except Exception as e:
        logger.warning(f"pdfplumber failed: {e}")
        return None


def extract_text_ocr(pdf_path: str | Path) -> Optional[str]:
    """
    OCR fallback for scanned/image-based PDFs.
    Requires: pytesseract, pdf2image, Pillow, and Tesseract-OCR installed.
    """
    try:
        from pdf2image import convert_from_path
        import pytesseract

        logger.info(f"Falling back to OCR for: {pdf_path}")
        images = convert_from_path(str(pdf_path), dpi=300)
        pages_text = []
        for i, img in enumerate(images):
            text = pytesseract.image_to_string(img, lang="eng")
            pages_text.append(text)
            logger.debug(f"  OCR Page {i+1}: {len(text)} chars")

        full_text = "\n".join(pages_text)
        logger.info(f"OCR extracted {len(full_text)} chars total")
        return full_text if full_text.strip() else None

    except ImportError:
        logger.error(
            "OCR dependencies not installed. "
            "Run: pip install pytesseract pdf2image Pillow\n"
            "Also install Tesseract-OCR: https://github.com/tesseract-ocr/tesseract"
        )
        return None
    except Exception as e:
        logger.error(f"OCR extraction failed: {e}")
        return None


def read_pdf(pdf_path: str | Path) -> str:
    """
    Main entry point. Tries pdfplumber first, falls back to OCR.
    
    Args:
        pdf_path: Path to the input PDF file.
    
    Returns:
        Extracted text as a string.
    
    Raises:
        ValueError: If no text could be extracted by any method.
    """
    pdf_path = Path(pdf_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a .pdf file, got: {pdf_path.suffix}")

    # Try pdfplumber first
    text = extract_text_pdfplumber(pdf_path)
    if text:
        return text

    # Fallback to OCR
    logger.warning("pdfplumber returned empty text — trying OCR fallback")
    text = extract_text_ocr(pdf_path)
    if text:
        return text

    raise ValueError(
        f"Could not extract any text from '{pdf_path}'. "
        "The PDF may be corrupted or password-protected."
    )
