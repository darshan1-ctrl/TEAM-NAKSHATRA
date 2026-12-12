# Team Nakshatra - Multi-Agent Resume Screening System
# Team Nakshatra — Multi-Agent Resume Screening System

**VertechX 14.0 AI Agent Arena**

## Overview
---

This project implements a multi-agent resume screening system with four specialized agents:
## System Architecture

1. **Extractor Agent** - Parses resumes (PDF/DOCnformation
2. **Skill Matcher Agent** - Matches extracted skills against job requirements
3. **Ranking Agent** - Ranks candidates based on
4. **Report & Email Agent** - Generates screening reports and sends email notifications
```
┌─────────────────┐
│  Upload 20      │
│  Resumes        │
│  (PDF/DOCX/TXT) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  ExtractorAgent │  ← Parses files, extracts: name, email, phone,
│                 │     experience_years, skills
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ SkillMatcherAgent│  ← Matches extracted skills against JD requirements
│                 │     (required + preferred),
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  RankingAgent   │  ← Computes composite score (0-100), ranks candidates,
│                 │     applies cutoff, flags mi
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ ReportAgent &   │  ← Generates per-candidate evaluation reports,
│ Email Dispatch  │     sends selection emails (
└─────────────────┘
```

## Setup Instructions
---

## Project Structure

```
.
├── app.py                      # Streamlit UI (entry point)
├── agents.py                   # 4-agent pipeli
├── parsers.py                  # Resume parsing (PDF/DOCX/TXT)
├── generate_sample_data.py     # Creates 20 tes
├── requirements.txt            # Dependencies
├── sample_data/
│   ├── job_description.txt     # Default JD for Python & AI Backend Engineer
│   └── resumes/
│       ├── resume_01.txt ... resume_06.txt   # Strong matches (6)
│       ├── resume_07.txt ... resume_12.txt   #
│       ├── resume_13.txt ... resume_16.txt   # Edge cases: missing fields (4)
│       └── resume_17.txt ... resume_20.txt   #
└── outputs/                    # Generated reports & email logs (gitignored)
```

---

## Edge Case Handling

| Edge Case | Detection | Handling |
|-----------|-----------|----------|
| **Missing email** | Extractor finds no email pate still ranked but marked incomplete |
| **Missing phone** | Extractor finds no phone pattern | Flags `MISSING_PHONE`, non-blocking |
| **Missing experience years** | No clear "X yeaING_EXPERIENCE`, score penalized |
| **Missing skills section** | Skills extraction returns empty | Flags `MISSING_SKILLS`, score heavily penalized |
| **Irrelevant experience** | Skill overlap < 10ELEVANT_EXPERIENCE`, score capped at 30 |
| **Dynamic JD reranking** | User edits JD in sidebar & clicks "Screen & Rerank" | Full pipeline re-runs on *already-uploaded* files — no re
-upload needed |

---

## Quick Start

### 1. Install Dependencies
```bash
python -m pip install -r requirements.txt
```

## Run Command
### 2. Generate Sample Data (20 resumes + JD)
```bash
python generate_sample_data.py
```
Creates `sample_data/job_description.txt` and `sugh `resume_20.txt`.

### 3. Launch the App
```bash
streamlit run app.py
```
 No newline at end of file
```
Opens at `http://localhost:8501`.

---

## Usage Flow

1. **Sidebar**: Edit Job Title / Job Description
2. **Main Panel**: Upload up to 20 resumes (PDF, DOCX, TXT)
3. **Click** "Run Multi-Agent Screening & Rerank
4. **View**:
   - Execution Trace (expandable, color-coded pe
   - Ranked Leaderboard (sortable, styled by selection status)
   - Candidate Evaluation Reports (expandable ca
5. **Email Dispatch**: Selected candidates listed → click "Send Selection Emails" → confirmation table + CSV download

---

## Key Features

- **4-Agent Pipeline**: Extractor → Skill Matcher → Ranking → Report & Email
- **Safe Sample Email Mode**: Simulates dispatch
- **Dynamic Reranking**: Change JD, re-screen instantly without re-uploading
- **Comprehensive Test Set**: 20 resumes coverin
- **Export Ready**: Download reports (TXT) and email logs (CSV)

---

## Requirements

- Python 3.9+
- `streamlit`, `pypdf`, `python-docx`, `openai`,

---

## Team Nakshatra

Built for **VertechX 14.0 AI Agent Arena**.
