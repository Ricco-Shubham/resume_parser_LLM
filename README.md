# 📄 Resume Parser

A production-ready NLP-powered Resume Parser that extracts structured information from PDF resumes and generates a clean, formatted output PDF.

## Features
- 📥 **PDF Input** — Text-based PDFs (pdfplumber) with OCR fallback for scanned PDFs
- 🧠 **NLP Extraction** — spaCy NER + regex for name, email, phone, URLs, skills, experience, education, projects
- 📤 **PDF Output** — Professional formatted PDF via ReportLab
- 🌐 **Web UI** — Streamlit interface with download buttons
- 💾 **JSON Export** — Intermediate structured JSON for debugging/integration

## Project Structure
```
resume_parser/
├── main.py                  # CLI entry point
├── app.py                   # Streamlit web UI
├── requirements.txt
├── modules/
│   ├── pdf_reader.py        # PDF text extraction
│   ├── preprocessor.py      # Text cleaning
│   ├── section_detector.py  # Section segmentation
│   ├── entity_extractor.py  # NLP entity extraction
│   ├── structurer.py        # JSON schema builder
│   └── pdf_generator.py     # Output PDF generation
├── utils/
│   ├── regex_patterns.py    # Regex patterns
│   └── helpers.py           # Shared utilities
└── output/                  # Generated files saved here
```

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Download spaCy model
```bash
python -m spacy download en_core_web_sm
```

## Usage

### CLI
```bash
cd NLP_practice/resume_parser
python main.py --input path/to/resume.pdf
# Outputs: output/parsed_<name>.json and output/parsed_<name>.pdf
```

### Web UI
```bash
cd NLP_practice/resume_parser
streamlit run app.py
# Open: http://localhost:8501
```

## Extracted Fields
| Field | Method |
|-------|--------|
| Name | spaCy PERSON NER + heuristic |
| Email | Regex |
| Phone | Regex |
| LinkedIn / GitHub | Regex |
| Summary | Section text |
| Experience | Rule-based + spaCy ORG NER |
| Education | Rule-based + degree keyword matching |
| Skills | Vocabulary matching (100+ skills) |
| Projects | Rule-based parsing |
| Certifications | Bullet extraction |
| Awards | Bullet extraction |
| Languages | Delimiter splitting |

## OCR Support (Optional)
For scanned/image PDFs, install:
```bash
pip install pytesseract pdf2image Pillow
# Also install Tesseract-OCR: https://github.com/tesseract-ocr/tesseract
```
Then uncomment the OCR lines in `requirements.txt`.
