"""
main.py
-------
CLI entry point for the Resume Parser pipeline.

Usage:
    python main.py --input path/to/resume.pdf
    python main.py --input path/to/resume.pdf --output output/
"""

import argparse
import sys
import os

# Add project root to path so modules can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.pdf_reader import read_pdf
from modules.preprocessor import preprocess
from modules.section_detector import detect_sections
from modules.entity_extractor import extract_all
from modules.structurer import structure_and_save
from modules.pdf_generator import generate_pdf
from utils.helpers import get_logger

logger = get_logger("resume_parser")


def parse_resume(pdf_path: str, output_dir: str = "output") -> dict:
    """
    Full pipeline: PDF → structured data + output PDF.
    
    Args:
        pdf_path: Path to input resume PDF.
        output_dir: Directory to save JSON and PDF outputs.
    
    Returns:
        Structured resume data as a dict.
    """
    logger.info("=" * 55)
    logger.info("  RESUME PARSER — Starting Pipeline")
    logger.info("=" * 55)

    # Step 1: Extract raw text from PDF
    logger.info("[1/6] Reading PDF...")
    raw_text = read_pdf(pdf_path)

    # Step 2: Preprocess text
    logger.info("[2/6] Preprocessing text...")
    clean = preprocess(raw_text)

    # Step 3: Detect sections
    logger.info("[3/6] Detecting sections...")
    sections = detect_sections(clean)

    # Step 4: Extract entities
    logger.info("[4/6] Extracting entities...")
    raw_data = extract_all(sections)

    # Step 5: Structure and save JSON
    logger.info("[5/6] Structuring data and saving JSON...")
    structured, json_path = structure_and_save(raw_data, output_dir)

    # Step 6: Generate output PDF
    logger.info("[6/6] Generating output PDF...")
    pdf_path_out = generate_pdf(structured, output_dir)

    logger.info("=" * 55)
    logger.info(f"  Done! Outputs saved to: {output_dir}/")
    logger.info(f"  JSON: {json_path.name}")
    logger.info(f"  PDF:  {pdf_path_out.name}")
    logger.info("=" * 55)

    return structured


def main():
    parser = argparse.ArgumentParser(
        description="Resume Parser — Extract structured info from a PDF resume.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --input my_resume.pdf
  python main.py --input my_resume.pdf --output results/
        """,
    )
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Path to the input resume PDF file.",
    )
    parser.add_argument(
        "--output", "-o",
        default="output",
        help="Directory to save output files (default: output/)",
    )
    args = parser.parse_args()

    try:
        result = parse_resume(args.input, args.output)
        name = result.get("personal_info", {}).get("name") or "Unknown"
        print(f"\n✅ Resume parsed successfully for: {name}")
        print(f"   Check the '{args.output}/' folder for JSON and PDF outputs.\n")
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        logger.exception("Unexpected error during parsing")
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
