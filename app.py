import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from agents import run_screening_pipeline, send_selection_emails

st.set_page_config(
    page_title="Team Nakshatra — Resume Screening System",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color:#f8fafc;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #94a3b8;
        margin-bottom: 2rem;
    }
    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .badge-selected { background: #dcfce7; color: #166534; }
    .badge-not-selected { background: #fee2e2; color: #991b1b; }
    .badge-warning { background: #fef3c7; color: #92400e; }
    .trace-line {
        font-family: 'Monospace', monospace;
        font-size: 0.85rem;
        padding: 0.25rem 0.5rem;
        margin: 0.1rem 0;
        border-radius: 4px;
    }
    .trace-extractor { background: #e0f2fe; color: #0369a1; }
    .trace-matcher { background: #f3e8ff; color: #7c3aed; }
    .trace-ranking { background: #fef3c7; color: #92400e; }
    .trace-report { background: #dcfce7; color: #166534; }
    .report-card {
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
        background: #f8fafc;
        color: #0f172a;
    }
    .metric-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
    .stButton>button[kind="primary"] {
        background: linear-gradient(90deg, #3b82f6, #2563eb);
        border: none;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

DEFAULT_JD = """Job Title: Python & AI Backend Engineer
Company: VertechX Innovations
Location: Bangalore, India (Hybrid)
Experience Required: 2-5 years
Employment Type: Full-time

About the Role:
We are seeking a talented Python & AI Backend Engineer to join our growing engineering team.
You will be responsible for designing, building, and maintaining scalable backend services and
AI-powered APIs that power our core products. You will work closely with ML engineers,
data scientists, and frontend developers to deliver high-performance, reliable systems.

Key Responsibilities:
- Design and develop RESTful APIs using FastAPI and Python 3.9+
- Build and optimize SQL databases (PostgreSQL, MySQL) for high-throughput applications
- Integrate and fine-tune Large Language Models (LLMs) into production pipelines
- Containerize services using Docker and deploy on Kubernetes/GCP/AWS
- Implement CI/CD pipelines with GitHub Actions/GitLab CI
- Write clean, tested, and well-documented code following best practices
- Collaborate with cross-functional teams to define API contracts and data models
- Monitor and optimize system performance, latency, and reliability

Required Skills:
- Python 3.9+ (expert level)
- FastAPI (or Flask/Django REST Framework) for building REST APIs
- SQL (PostgreSQL, MySQL) - query optimization, schema design
- Git version control
- Docker containerization
- Experience with LLMs (OpenAI API, Hugging Face, LangChain, or similar)
- Strong understanding of async programming in Python (asyncio, aiohttp)

Preferred Skills:
- Kubernetes (GKE/EKS/AKS)
- Redis, Celery for task queues
- Vector databases (Pinecone, Weaviate, Qdrant)
- Prometheus/Grafana for observability
- Experience with RAG pipelines and embedding models
- Test-driven development (pytest)

Qualifications:
- Bachelor's/Master's in Computer Science or related field
- 2-5 years of professional backend development experience
- Proven track record of shipping production-grade APIs
- Strong problem-solving and communication skills
"""

def init_session_state():
    defaults = {
        "screening_results": None,
        "execution_trace": [],
        "reports": {},
        "emails_sent": None,
        "job_description": DEFAULT_JD,
        "job_title": "Python & AI Engineer",
        "cutoff_score": 60,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

def render_sidebar():
    with st.sidebar:
        st.markdown("### ⚙️ Configuration")

        st.session_state.job_title = st.text_input(
            "Job Title",
            value=st.session_state.job_title,
            help="Title for the position being screened"
        )

        st.session_state.job_description = st.text_area(
            "Job Description",
            value=st.session_state.job_description,
            height=300,
            help="Edit requirements — clicking 'Screen & Rerank' will immediately rerank all uploaded resumes"
        )

        st.session_state.cutoff_score = st.slider(
            "Selection Cutoff Score",
            min_value=0,
            max_value=100,
            value=st.session_state.cutoff_score,
            help="Candidates scoring at or above this threshold will be marked 'Selected'"
        )

        with st.expander("📧 SMTP Configuration (Optional)", expanded=False):
            st.markdown("**Safe Sample Email Dispatch Mode** — Emails are simulated and logged. No real emails sent.")
            st.text_input("SMTP Host", value="smtp.example.com", disabled=True)
            st.number_input("SMTP Port", value=587, disabled=True)
            st.text_input("Username", value="demo@example.com", disabled=True)
            st.text_input("Password", type="password", value="••••••••", disabled=True)
            st.checkbox("Use TLS", value=True, disabled=True)
            st.caption("Enable real SMTP by modifying agents.py send_selection_emails()")

def render_file_uploader():
    st.markdown("### 📄 Upload Resumes")
    uploaded_files = st.file_uploader(
        "Drag and drop or click to browse",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        help="Upload up to 20 resumes (PDF, DOCX, or TXT format)"
    )

    if uploaded_files:
        count = len(uploaded_files)
        st.markdown(f'<span class="badge" style="background:#dbeafe;color:#1e40af;">{count} file{"s" if count != 1 else ""} uploaded</span>', unsafe_allow_html=True)
        if count > 20:
            st.warning("⚠️ Maximum 20 files allowed. Only the first 20 will be processed.")
            uploaded_files = uploaded_files[:20]
    else:
        st.info("No files uploaded yet. Upload resumes to begin screening.")

    return uploaded_files

def render_trace(trace: List[str]):
    with st.expander("🔍 Multi-Agent Execution Trace", expanded=False):
        if not trace:
            st.info("No execution trace available. Run screening to see agent logs.")
            return

        for line in trace:
            css_class = "trace-line"
            if "[EXTRACTOR AGENT]" in line:
                css_class += " trace-extractor"
            elif "[MATCHER AGENT]" in line:
                css_class += " trace-matcher"
            elif "[RANKING AGENT]" in line:
                css_class += " trace-ranking"
            elif "[REPORT & EMAIL AGENT]" in line:
                css_class += " trace-report"
            st.markdown(f'<div class="{css_class}">{line}</div>', unsafe_allow_html=True)

def render_leaderboard(results: List[Dict[str, Any]], cutoff: int):
    st.markdown("### 🏆 Ranked Leaderboard")

    if not results:
        st.info("Run screening to see ranked candidates.")
        return

    df_data = []
    for r in results:
        score = r.get("score", 0)
        selected = score >= cutoff
        df_data.append({
            "Rank": r.get("rank", "—"),
            "Candidate Name": r.get("name", "Unknown"),
            "Email": r.get("email", "N/A"),
            "Score": f"{score}/100",
            "Matched Skills": ", ".join(r.get("matched_skills", [])) or "—",
            "Missing Info Flags": ", ".join(r.get("missing_info_flags", [])) or "—",
            "Irrelevant Experience": "⚠️ Yes" if r.get("irrelevant_experience") else "✅ No",
            "Selection Status": "Selected" if selected else "Not Selected"
        })

    df = pd.DataFrame(df_data)

    def style_status(val):
        if val == "Selected":
            return "background-color: #dcfce7; color: #166534; font-weight: 600;"
        elif val == "Not Selected":
            return "background-color: #fee2e2; color: #991b1b;"
        return ""

    def style_irrelevant(val):
        if "Yes" in str(val):
            return "background-color: #fef3c7; color: #92400e; font-weight: 600;"
        return ""

    styled = df.style.map(style_status, subset=["Selection Status"]).map(style_irrelevant, subset=["Irrelevant Experience"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

def render_reports(reports: Dict[str, str]):
    st.markdown("### 📋 Candidate Evaluation Reports")

    if not reports:
        st.info("Reports will appear here after screening completes.")
        return

    for name, report in reports.items():
        with st.expander(f"📄 {name}", expanded=False):
            st.markdown(f'<div class="report-card">{report}</div>', unsafe_allow_html=True)

    all_reports = "\n\n" + "="*80 + "\n\n".join([f"CANDIDATE: {name}\n\n{report}" for name, report in reports.items()])
    st.download_button(
        label="📥 Download All Reports (TXT)",
        data=all_reports,
        file_name=f"screening_reports_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        mime="text/plain"
    )

def render_email_dispatch(emails_sent: Optional[List[Dict]]):
    st.markdown("### 📧 Selection Email Dispatch")

    if emails_sent is None:
        st.info("Run screening and select candidates to enable email dispatch.")
        return

    if not emails_sent:
        st.warning("No candidates selected for email dispatch (no candidates met cutoff score).")
        return

    df = pd.DataFrame(emails_sent)
    st.dataframe(df, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download Email Log (CSV)",
        data=csv,
        file_name=f"email_dispatch_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

def main():
    init_session_state()

    st.markdown('<div class="main-header">Team Nakshatra — Multi-Agent Resume Screening & Selection System</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">VertechX 14.0 AI Agent Arena | 4-Agent Pipeline: Extractor → Skill Matcher → Ranking → Report & Email</div>', unsafe_allow_html=True)

    render_sidebar()

    uploaded_files = render_file_uploader()

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        run_btn = st.button(
            "🚀 Run Multi-Agent Screening & Rerank",
            type="primary",
            use_container_width=True,
            disabled=not uploaded_files
        )

    if run_btn and uploaded_files:
        with st.spinner("Running multi-agent screening pipeline..."):
            try:
                results, trace, reports = run_screening_pipeline(
                    uploaded_files=uploaded_files,
                    job_description=st.session_state.job_description,
                    job_title=st.session_state.job_title,
                    cutoff_score=st.session_state.cutoff_score
                )
                st.session_state.screening_results = results
                st.session_state.execution_trace = trace
                st.session_state.reports = reports
                st.session_state.emails_sent = None
                st.success(f"✅ Screening complete! Processed {len(results)} candidates.")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Screening failed: {str(e)}")
                st.exception(e)

    st.markdown("---")

    render_trace(st.session_state.execution_trace)

    if st.session_state.screening_results:
        render_leaderboard(st.session_state.screening_results, st.session_state.cutoff_score)
        render_reports(st.session_state.reports)

        st.markdown("---")

        selected_candidates = [
            r for r in st.session_state.screening_results
            if r.get("score", 0) >= st.session_state.cutoff_score
        ]

        st.markdown("### 📧 Selection Email Dispatch")

        if selected_candidates:
            st.markdown(f"**{len(selected_candidates)} candidate(s) meet the cutoff score ({st.session_state.cutoff_score}):**")
            for c in selected_candidates:
                st.markdown(f"- **{c.get('name', 'Unknown')}** — {c.get('email', 'N/A')} (Score: {c.get('score', 0)}/100)")

            if st.button("📤 Send Selection Emails to Selected Candidates", type="primary", use_container_width=True):
                with st.spinner("Dispatching selection emails..."):
                    try:
                        email_results = send_selection_emails(
                            selected_candidates=selected_candidates,
                            job_title=st.session_state.job_title,
                            cutoff_score=st.session_state.cutoff_score
                        )
                        st.session_state.emails_sent = email_results
                        st.success(f"✅ Dispatched {len(email_results)} selection email(s) in Sample Mode.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Email dispatch failed: {str(e)}")
                        st.exception(e)
        else:
            st.info("No candidates meet the current cutoff score. Adjust the slider or review candidates.")

        render_email_dispatch(st.session_state.emails_sent)

if __name__ == "__main__":
    main()