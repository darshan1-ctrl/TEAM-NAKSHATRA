
# Team Nakshatra - Multi-Agent Resume Screening System

**VertechX 14.0 AI Agent Arena**

## Overview

This project implements a multi-agent resume screening system with four specialized agents:

1. **Extractor Agent** - Parses resumes (PDF/DOCX) and extracts structured candidate information
2. **Skill Matcher Agent** - Matches extracted skills against job requirements
3. **Ranking Agent** - Ranks candidates based on skill match scores and relevance
4. **Report & Email Agent** - Generates screening reports and sends email notifications

## Setup Instructions

```bash
python -m pip install -r requirements.txt

Run Command

streamlit run app.py