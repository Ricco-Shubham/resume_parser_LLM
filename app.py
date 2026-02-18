"""
app.py
------
Streamlit web UI for the Resume Parser.

Run with:
    streamlit run app.py
"""

import sys
import os
import json
import tempfile
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Resume Parser",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    
    .main-header {
        background: linear-gradient(135deg, #1a3c5e 0%, #2980b9 100%);
        padding: 2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        color: white;
        text-align: center;
    }
    .main-header h1 { font-size: 2.4rem; font-weight: 700; margin: 0; }
    .main-header p  { font-size: 1rem; opacity: 0.85; margin-top: 0.5rem; }
    
    .section-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 1rem;
    }
    .section-card h3 {
        color: #1a3c5e;
        font-size: 1rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
        border-bottom: 2px solid #2980b9;
        padding-bottom: 0.3rem;
    }
    .info-chip {
        display: inline-block;
        background: #e8f4fd;
        color: #1a3c5e;
        border-radius: 20px;
        padding: 3px 12px;
        margin: 3px;
        font-size: 0.85rem;
        font-weight: 500;
    }
    .skill-chip {
        display: inline-block;
        background: linear-gradient(135deg, #1a3c5e, #2980b9);
        color: white;
        border-radius: 20px;
        padding: 4px 14px;
        margin: 3px;
        font-size: 0.82rem;
        font-weight: 500;
    }
    .exp-card {
        border-left: 3px solid #2980b9;
        padding-left: 1rem;
        margin-bottom: 1rem;
    }
    .exp-role { font-weight: 600; color: #1a3c5e; font-size: 0.95rem; }
    .exp-company { color: #2980b9; font-size: 0.88rem; }
    .exp-duration { color: #7f8c8d; font-size: 0.82rem; font-style: italic; }
    
    .stButton > button {
        background: linear-gradient(135deg, #1a3c5e, #2980b9);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        width: 100%;
    }
    .stButton > button:hover { opacity: 0.9; }
    
    .upload-area {
        border: 2px dashed #2980b9;
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
        background: #f0f8ff;
    }
    .success-banner {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 8px;
        padding: 0.8rem 1.2rem;
        color: #155724;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)


# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>📄 Resume Parser</h1>
    <p>Upload your PDF resume and get structured information extracted instantly</p>
</div>
""", unsafe_allow_html=True)


# ── File Upload ────────────────────────────────────────────────────────────────
col_upload, col_info = st.columns([1, 1], gap="large")

with col_upload:
    st.markdown("### 📤 Upload Resume")
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"],
        help="Upload your resume in PDF format (text-based PDFs work best)",
        label_visibility="collapsed",
    )

    if uploaded_file:
        st.markdown(
            f'<div class="success-banner">✅ File uploaded: <b>{uploaded_file.name}</b> '
            f'({uploaded_file.size / 1024:.1f} KB)</div>',
            unsafe_allow_html=True,
        )
        st.markdown("<br>", unsafe_allow_html=True)
        parse_btn = st.button("🔍 Parse Resume", use_container_width=True)
    else:
        st.info("👆 Upload a PDF resume to get started")
        parse_btn = False

with col_info:
    st.markdown("### ℹ️ What gets extracted?")
    st.markdown("""
    | Field | Details |
    |-------|---------|
    | 👤 **Name** | Full name from header |
    | 📧 **Email** | Contact email |
    | 📱 **Phone** | Phone number |
    | 🔗 **Links** | LinkedIn, GitHub, URLs |
    | 💼 **Experience** | Companies, roles, duration |
    | 🎓 **Education** | Degrees, institutions, grades |
    | 🛠️ **Skills** | Technical & soft skills |
    | 🚀 **Projects** | Title, description, tech stack |
    | 🏆 **Awards** | Achievements & certifications |
    """)


# ── Parse & Display ────────────────────────────────────────────────────────────
if uploaded_file and parse_btn:
    with st.spinner("🔄 Parsing your resume... This may take a moment."):
        try:
            from main import parse_resume

            # Save uploaded file to a temp location
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                tmp.write(uploaded_file.read())
                tmp_path = tmp.name

            # Run the pipeline
            with tempfile.TemporaryDirectory() as tmp_out:
                result = parse_resume(tmp_path, tmp_out)

                # Read the generated PDF for download
                from utils.helpers import sanitize_filename
                name = result.get("personal_info", {}).get("name") or "resume"
                pdf_out = Path(tmp_out) / f"parsed_{sanitize_filename(name)}.pdf"
                json_out = Path(tmp_out) / f"parsed_{sanitize_filename(name)}.json"

                pdf_bytes = pdf_out.read_bytes() if pdf_out.exists() else None
                json_str = json_out.read_text(encoding="utf-8") if json_out.exists() else None

            # Clean up temp input file
            os.unlink(tmp_path)

            st.success("✅ Resume parsed successfully!")

            # ── Results Display ────────────────────────────────────────────────
            st.markdown("---")
            st.markdown("## 📋 Extracted Information")

            info = result.get("personal_info", {})

            # Personal Info Card
            st.markdown('<div class="section-card"><h3>👤 Personal Information</h3>', unsafe_allow_html=True)
            pi_col1, pi_col2 = st.columns(2)
            with pi_col1:
                st.markdown(f"**Name:** {info.get('name') or '—'}")
                st.markdown(f"**Email:** {info.get('email') or '—'}")
                st.markdown(f"**Phone:** {info.get('phone') or '—'}")
            with pi_col2:
                st.markdown(f"**LinkedIn:** {info.get('linkedin') or '—'}")
                st.markdown(f"**GitHub:** {info.get('github') or '—'}")
                st.markdown(f"**Location:** {info.get('location') or '—'}")
            st.markdown('</div>', unsafe_allow_html=True)

            # Summary
            if result.get("summary"):
                st.markdown('<div class="section-card"><h3>📝 Professional Summary</h3>', unsafe_allow_html=True)
                st.write(result["summary"])
                st.markdown('</div>', unsafe_allow_html=True)

            # Skills
            if result.get("skills"):
                st.markdown('<div class="section-card"><h3>🛠️ Skills</h3>', unsafe_allow_html=True)
                chips = "".join(
                    f'<span class="skill-chip">{s.title()}</span>'
                    for s in result["skills"]
                )
                st.markdown(chips, unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            # Experience
            if result.get("experience"):
                st.markdown('<div class="section-card"><h3>💼 Work Experience</h3>', unsafe_allow_html=True)
                for exp in result["experience"]:
                    role = exp.get("role", "")
                    company = exp.get("company", "")
                    duration = exp.get("duration", "")
                    responsibilities = exp.get("responsibilities", [])
                    st.markdown(f'<div class="exp-card">', unsafe_allow_html=True)
                    if role:
                        st.markdown(f'<div class="exp-role">{role}</div>', unsafe_allow_html=True)
                    if company:
                        st.markdown(f'<div class="exp-company">{company}</div>', unsafe_allow_html=True)
                    if duration:
                        st.markdown(f'<div class="exp-duration">{duration}</div>', unsafe_allow_html=True)
                    for r in responsibilities[:4]:
                        st.markdown(f"• {r}")
                    st.markdown('</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

            # Education
            if result.get("education"):
                st.markdown('<div class="section-card"><h3>🎓 Education</h3>', unsafe_allow_html=True)
                for edu in result["education"]:
                    degree = edu.get("degree", "")
                    institution = edu.get("institution", "")
                    year = edu.get("year", "")
                    grade = edu.get("grade", "")
                    parts = [p for p in [institution, year, grade] if p]
                    st.markdown(f"**{degree}**" if degree else "")
                    if parts:
                        st.markdown(f"*{' | '.join(parts)}*")
                    st.markdown("")
                st.markdown('</div>', unsafe_allow_html=True)

            # Projects
            if result.get("projects"):
                st.markdown('<div class="section-card"><h3>🚀 Projects</h3>', unsafe_allow_html=True)
                for proj in result["projects"]:
                    title = proj.get("title", "")
                    desc = proj.get("description", "")
                    tech = proj.get("tech_stack", [])
                    if title:
                        st.markdown(f"**{title}**")
                    if desc:
                        st.write(desc[:200] + ("..." if len(desc) > 200 else ""))
                    if tech:
                        chips = "".join(f'<span class="info-chip">{t}</span>' for t in tech)
                        st.markdown(chips, unsafe_allow_html=True)
                    st.markdown("")
                st.markdown('</div>', unsafe_allow_html=True)

            # Certifications & Awards
            cert_col, award_col = st.columns(2)
            with cert_col:
                if result.get("certifications"):
                    st.markdown('<div class="section-card"><h3>📜 Certifications</h3>', unsafe_allow_html=True)
                    for c in result["certifications"]:
                        st.markdown(f"• {c}")
                    st.markdown('</div>', unsafe_allow_html=True)
            with award_col:
                if result.get("awards"):
                    st.markdown('<div class="section-card"><h3>🏆 Awards</h3>', unsafe_allow_html=True)
                    for a in result["awards"]:
                        st.markdown(f"• {a}")
                    st.markdown('</div>', unsafe_allow_html=True)

            # ── Download Buttons ───────────────────────────────────────────────
            st.markdown("---")
            st.markdown("### 📥 Download Results")
            dl_col1, dl_col2 = st.columns(2)

            with dl_col1:
                if pdf_bytes:
                    st.download_button(
                        label="📄 Download Parsed PDF",
                        data=pdf_bytes,
                        file_name=f"parsed_{sanitize_filename(name)}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                    )
            with dl_col2:
                if json_str:
                    st.download_button(
                        label="📊 Download JSON Data",
                        data=json_str,
                        file_name=f"parsed_{sanitize_filename(name)}.json",
                        mime="application/json",
                        use_container_width=True,
                    )

            # Raw JSON expander
            with st.expander("🔍 View Raw JSON"):
                st.json(result)

        except Exception as e:
            st.error(f"❌ Error parsing resume: {e}")
            st.exception(e)

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#7f8c8d; font-size:0.85rem;'>"
    "Resume Parser • Built with spaCy, pdfplumber & ReportLab"
    "</p>",
    unsafe_allow_html=True,
)
