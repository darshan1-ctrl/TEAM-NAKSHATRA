#!/usr/bin/env python3
"""
Generates sample job description and 20 resumes for testing the
Multi-Agent Resume Screening System.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
SAMPLE_DIR = BASE_DIR / "sample_data"
RESUMES_DIR = SAMPLE_DIR / "resumes"

JOB_DESCRIPTION = """Job Title: Python & AI Backend Engineer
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

Benefits:
- Competitive salary and equity
- Health insurance for you and family
- Learning budget (courses, conferences, books)
- Flexible working hours
- Modern equipment (MacBook Pro / Linux laptop of choice)
"""

STRONG_CANDIDATES = [
    {
        "id": "01",
        "name": "Arjun Sharma",
        "email": "candidate01@example.com",
        "phone": "+91-98765-43210",
        "experience_years": 4,
        "skills": "Python, FastAPI, PostgreSQL, Docker, Git, OpenAI API, LangChain, Redis, Kubernetes, asyncio, pytest",
        "summary": "Backend engineer with 4 years experience building scalable APIs and integrating LLMs into production systems. Led migration from Flask to FastAPI reducing latency by 40%.",
        "experience": """Senior Backend Engineer | TechCorp Solutions | 2021-Present
- Designed and maintained 15+ REST APIs using FastAPI serving 100K+ daily requests
- Integrated GPT-4 and Llama-2 via LangChain for document Q&A feature
- Optimized PostgreSQL queries reducing p95 latency from 800ms to 120ms
- Containerized microservices with Docker, deployed on GKE using Helm charts
- Implemented CI/CD pipelines with GitHub Actions (test, build, deploy)

Backend Developer | StartupXYZ | 2019-2021
- Built REST APIs with Flask and SQLAlchemy for fintech platform
- Designed database schema for transaction processing system
- Automated deployment with Docker Compose and Ansible
- Wrote comprehensive unit and integration tests (pytest, 85% coverage)""",
        "education": "B.Tech Computer Science, IIT Delhi (2019)",
        "projects": "RAG-based Knowledge Base: Built internal tool using FastAPI, Pinecone, and OpenAI embeddings for semantic search across 50K documents. Reduced support ticket resolution time by 60%."
    },
    {
        "id": "02",
        "name": "Priya Nair",
        "email": "candidate02@example.com",
        "phone": "+91-98765-43211",
        "experience_years": 3,
        "skills": "Python, FastAPI, SQLAlchemy, PostgreSQL, Docker, Git, Hugging Face Transformers, LangChain, Celery, Redis, pytest",
        "summary": "AI-focused backend engineer with 3 years building ML-powered APIs. Expertise in RAG pipelines, vector databases, and production LLM deployment.",
        "experience": """AI Backend Engineer | DataMind AI | 2022-Present
- Developed FastAPI services for LLM inference (GPT-3.5, Mistral-7B) with streaming responses
- Built RAG pipeline with LangChain, ChromaDB, and sentence-transformers
- Implemented async task processing with Celery and Redis for batch LLM jobs
- Optimized embedding generation reducing cost by 35% via caching
- Set up monitoring with Prometheus/Grafana for LLM latency and token usage

Software Engineer | CloudNine Systems | 2020-2022
- Maintained Python microservices (FastAPI, PostgreSQL) for SaaS platform
- Wrote database migrations with Alembic, implemented connection pooling
- Dockerized services, managed deployments on AWS ECS""",
        "education": "M.Tech Data Science, IIIT Bangalore (2020)",
        "projects": "Semantic Code Search: Fine-tuned CodeBERT embeddings for internal codebase search. Built FastAPI wrapper with 50ms p99 latency."
    },
    {
        "id": "03",
        "name": "Rahul Verma",
        "email": "candidate03@example.com",
        "phone": "+91-98765-43212",
        "experience_years": 5,
        "skills": "Python, FastAPI, Django REST Framework, PostgreSQL, MySQL, Docker, Kubernetes, Git, OpenAI API, Anthropic API, LangChain, LlamaIndex, asyncio, aiohttp",
        "summary": "Senior backend engineer with 5 years experience. Deep expertise in building high-throughput APIs, LLM integration, and cloud-native architectures.",
        "experience": """Lead Backend Engineer | FinTech Innovations | 2020-Present
- Architected event-driven microservices using FastAPI, Kafka, and PostgreSQL
- Integrated multiple LLM providers (OpenAI, Anthropic, local Llama-3) with fallback logic
- Built prompt engineering framework with versioning and A/B testing
- Designed multi-tenant vector search with Weaviate for document retrieval
- Mentored 4 junior engineers, established code review standards

Backend Developer | EnterpriseSoft | 2018-2020
- Developed REST APIs with Django REST Framework and PostgreSQL
- Implemented OAuth2/JWT authentication and RBAC
- Migrated monolith to microservices with Docker and Kubernetes""",
        "education": "B.E. Computer Engineering, NIT Surathkal (2018)",
        "projects": "LLM Gateway: Unified API layer for 5+ LLM providers with rate limiting, caching, and cost tracking. Processes 2M+ requests/month."
    },
    {
        "id": "04",
        "name": "Sneha Reddy",
        "email": "candidate04@example.com",
        "phone": "+91-98765-43213",
        "experience_years": 3,
        "skills": "Python, FastAPI, PostgreSQL, SQLAlchemy, Docker, Git, OpenAI API, LangChain, Pinecone, Redis, Celery, pytest, GitHub Actions",
        "summary": "Full-stack backend engineer specializing in AI/ML integration. 3 years shipping production RAG systems and conversational AI APIs.",
        "experience": """Backend Engineer (AI) | ConversaAI | 2021-Present
- Built conversational AI backend with FastAPI, WebSockets for real-time streaming
- Implemented RAG with LangChain + Pinecone for 100K+ document corpus
- Designed multi-turn conversation management with context window optimization
- Set up automated eval pipeline for LLM response quality (pytest + custom metrics)
- Reduced inference costs 45% via semantic caching with Redis

Junior Backend Developer | WebScale Technologies | 2020-2021
- Developed REST APIs with FastAPI and PostgreSQL for e-commerce platform
- Wrote unit/integration tests, configured GitHub Actions CI/CD
- Assisted in Docker migration from bare-metal deployment""",
        "education": "B.Tech Information Technology, VIT Vellore (2020)",
        "projects": "AI Code Reviewer: GitHub Action that uses GPT-4 to review PRs. Built with FastAPI, processes 500+ PRs/day across organization."
    },
    {
        "id": "05",
        "name": "Vikram Singh",
        "email": "candidate05@example.com",
        "phone": "+91-98765-43214",
        "experience_years": 4,
        "skills": "Python, FastAPI, PostgreSQL, MongoDB, Docker, Kubernetes, Git, Hugging Face, LangChain, LlamaIndex, Qdrant, asyncio, Prometheus",
        "summary": "Backend engineer with 4 years experience in scalable systems and ML ops. Strong in vector databases, LLM fine-tuning pipelines, and cloud-native deployment.",
        "experience": """ML Platform Engineer | NeuralNet Labs | 2021-Present
- Built model serving infrastructure with FastAPI, Triton Inference Server
- Implemented LLM fine-tuning pipeline (LoRA/QLoRA) with Hugging Face Trainer
- Designed vector search with Qdrant for recommendation engine (10M+ vectors)
- Automated model deployment with ArgoCD on Kubernetes
- Implemented observability stack: Prometheus, Grafana, Jaeger tracing

Backend Developer | DataFlow Inc | 2019-2021
- Built ETL pipelines with Python, Airflow, PostgreSQL
- Developed REST APIs for data catalog service (FastAPI)
- Containerized workflows with Docker, deployed on EKS""",
        "education": "M.Sc. Computer Science, University of Hyderabad (2019)",
        "projects": "Distributed LLM Inference: Implemented tensor parallelism for Llama-3-70B across 4 GPUs. FastAPI gateway with request batching achieving 2x throughput."
    },
    {
        "id": "06",
        "name": "Ananya Gupta",
        "email": "candidate06@example.com",
        "phone": "+91-98765-43215",
        "experience_years": 2,
        "skills": "Python, FastAPI, PostgreSQL, Docker, Git, OpenAI API, LangChain, ChromaDB, Redis, pytest, GitHub Actions, SQLAlchemy",
        "summary": "Early-career backend engineer with strong foundations in Python, APIs, and LLM integration. 2 years building production RAG applications.",
        "experience": """Backend Engineer | InnovateAI | 2022-Present
- Developed FastAPI microservices for document processing pipeline
- Built RAG system with LangChain + ChromaDB for legal document analysis
- Implemented async document parsing (PDF, DOCX) with pdfplumber, python-docx
- Wrote comprehensive test suite (pytest, 90% coverage)
- Configured GitHub Actions CI/CD with automated security scanning

Software Engineer Intern | TechMahindra | 2021-2022
- Assisted in REST API development with Flask and MySQL
- Learned Docker, Git workflows, and agile practices
- Built internal dashboard with FastAPI and React""",
        "education": "B.Tech Computer Science, BITS Pilani (2022)",
        "projects": "Resume Analyzer: FastAPI service that extracts skills, experience from resumes using GPT-4. Deployed on Render with PostgreSQL backend."
    }
]

MODERATE_CANDIDATES = [
    {
        "id": "07",
        "name": "Karthik Iyer",
        "email": "candidate07@example.com",
        "phone": "+91-98765-43216",
        "experience_years": 4,
        "skills": "Python, Flask, PostgreSQL, Docker, Git, REST APIs, SQLAlchemy, pytest",
        "summary": "Backend engineer with 4 years experience in Python web development. Strong in Flask and SQL but no FastAPI or LLM experience.",
        "experience": """Senior Backend Developer | E-Commerce Plus | 2020-Present
- Maintained Flask-based REST APIs for high-traffic e-commerce platform
- Optimized PostgreSQL with indexing, partitioning for 50M+ rows
- Dockerized applications, deployed on AWS ECS
- Implemented caching with Redis, reduced DB load by 60%

Backend Developer | StartupHub | 2018-2020
- Built internal tools with Flask, SQLAlchemy, MySQL
- Wrote unit tests, set up Jenkins CI pipeline""",
        "education": "B.E. Computer Science, Anna University (2018)",
        "projects": "Inventory Management API: Flask REST API with PostgreSQL for warehouse operations."
    },
    {
        "id": "08",
        "name": "Meera Joshi",
        "email": "candidate08@example.com",
        "phone": "+91-98765-43217",
        "experience_years": 3,
        "skills": "Python, FastAPI, MongoDB, Docker, Git, OpenAI API, LangChain, Redis",
        "summary": "Backend engineer with FastAPI and LLM experience but uses MongoDB instead of SQL. No Kubernetes or production LLM deployment experience.",
        "experience": """Backend Engineer | ChatBot Co | 2021-Present
- Built chatbot backend with FastAPI, MongoDB, WebSocket support
- Integrated OpenAI API for conversational flows
- Used LangChain for prompt management and chaining
- Containerized with Docker, deployed on Heroku

Junior Developer | CodeCraft | 2020-2021
- Developed REST APIs with FastAPI and MongoDB
- Learned Docker basics, Git workflows""",
        "education": "B.Tech IT, SRM University (2020)",
        "projects": "Customer Support Bot: FastAPI + MongoDB + OpenAI GPT-3.5 for automated ticket resolution."
    },
    {
        "id": "09",
        "name": "Rohit Malhotra",
        "email": "candidate09@example.com",
        "phone": "+91-98765-43218",
        "experience_years": 5,
        "skills": "Python, Django, Django REST Framework, PostgreSQL, Docker, Git, Celery, Redis, Kubernetes",
        "summary": "Experienced backend engineer with strong Django, SQL, and DevOps skills. No FastAPI or LLM/AI experience.",
        "experience": """Staff Engineer | Banking Systems Ltd | 2019-Present
- Lead Django REST Framework APIs for core banking platform
- Designed complex PostgreSQL schemas with triggers, stored procedures
- Managed Kubernetes clusters (GKE) for 50+ microservices
- Implemented event-driven architecture with Celery/RabbitMQ

Senior Developer | FinServe | 2017-2019
- Built financial APIs with Django, PostgreSQL
- Automated deployments with Ansible, Docker""",
        "education": "M.Tech Software Engineering, IISc Bangalore (2017)",
        "projects": "Transaction Processing Engine: Django + PostgreSQL handling 10K TPS with ACID guarantees."
    },
    {
        "id": "10",
        "name": "Divya Krishnan",
        "email": "candidate10@example.com",
        "phone": "+91-98765-43219",
        "experience_years": 2,
        "skills": "Python, FastAPI, PostgreSQL, SQLAlchemy, Docker, Git, Hugging Face Transformers, pytest",
        "summary": "Junior backend engineer with FastAPI, SQL, and basic Hugging Face experience. No LangChain, no production LLM deployment, no Redis/Kubernetes.",
        "experience": """Backend Developer | AI Startup | 2022-Present
- Built FastAPI services for model inference (Hugging Face Transformers)
- Used SQLAlchemy with PostgreSQL for metadata storage
- Dockerized services, basic CI/CD with GitHub Actions
- Wrote unit/integration tests with pytest

Intern | Tech Solutions | 2021-2022
- Assisted in Python script development for data processing
- Learned Git, Docker basics""",
        "education": "B.Tech CSE, Amrita University (2022)",
        "projects": "Text Classification API: FastAPI wrapper around BERT model for sentiment analysis."
    },
    {
        "id": "11",
        "name": "Amit Patel",
        "email": "candidate11@example.com",
        "phone": "+91-98765-43220",
        "experience_years": 3,
        "skills": "Python, FastAPI, PostgreSQL, Docker, Git, OpenAI API, LangChain, Kubernetes",
        "summary": "Backend engineer with FastAPI, SQL, LLM integration, and K8s. Missing Redis/Celery for async task queues and vector database experience.",
        "experience": """Backend Engineer | DocumentAI | 2021-Present
- Developed FastAPI APIs for document processing with GPT-4
- Used LangChain for document loading, chunking, embedding
- Deployed on Kubernetes (EKS) with Helm charts
- PostgreSQL for metadata, S3 for document storage

Developer | CloudApps | 2020-2021
- Built REST APIs with FastAPI and PostgreSQL
- Dockerized applications, learned Kubernetes basics""",
        "education": "B.E. Computer Engineering, DAIICT (2020)",
        "projects": "Contract Analyzer: FastAPI + LangChain + OpenAI for legal clause extraction. Deployed on EKS."
    },
    {
        "id": "12",
        "name": "Shreya Desai",
        "email": "candidate12@example.com",
        "phone": "+91-98765-43221",
        "experience_years": 4,
        "skills": "Python, FastAPI, MySQL, Docker, Git, LangChain, Pinecone, OpenAI API, asyncio",
        "summary": "Backend engineer with FastAPI, LLM/RAG experience using Pinecone. Uses MySQL instead of PostgreSQL. No Kubernetes, no Redis/Celery.",
        "experience": """Senior Backend Engineer | KnowledgeBase Inc | 2020-Present
- Built RAG-powered search API with FastAPI, LangChain, Pinecone
- Integrated OpenAI embeddings and GPT-4 for answer generation
- MySQL for user management and analytics
- Async processing with asyncio/aiohttp for concurrent requests

Backend Developer | DataCorp | 2018-2020
- Developed REST APIs with Flask, MySQL
- Migrated to FastAPI in 2019""",
        "education": "B.Tech Computer Science, NIT Trichy (2018)",
        "projects": "Enterprise Search: FastAPI + Pinecone + GPT-4 for semantic search across internal wikis."
    }
]

EDGE_CASE_CANDIDATES = [
    {
        "id": "13",
        "name": "Missing Email Candidate",
        "email": "",  # MISSING EMAIL
        "phone": "+91-98765-43222",
        "experience_years": 3,
        "skills": "Python, FastAPI, PostgreSQL, Docker, Git, OpenAI API, LangChain",
        "summary": "Backend engineer with 3 years FastAPI and LLM experience. Contact email not provided.",
        "experience": """Backend Engineer | TechStart | 2021-Present
- Built FastAPI services with PostgreSQL
- Integrated OpenAI API for text generation
- Docker deployment, Git workflows""",
        "education": "B.Tech CSE, University of Mumbai (2021)",
        "projects": "API Gateway: FastAPI gateway for microservices with rate limiting."
    },
    {
        "id": "14",
        "name": "Missing Phone Candidate",
        "email": "candidate14@example.com",
        "phone": "",  # MISSING PHONE
        "experience_years": 4,
        "skills": "Python, FastAPI, PostgreSQL, Docker, Kubernetes, Git, LangChain, Pinecone, Redis",
        "summary": "Experienced backend engineer with strong FastAPI, LLM, and K8s skills. Phone number not listed.",
        "experience": """Senior Backend Engineer | AI Platform Co | 2020-Present
- Architected LLM-powered APIs with FastAPI
- Built RAG with LangChain + Pinecone
- Kubernetes deployment with Helm, ArgoCD
- Redis for caching and session management""",
        "education": "M.Tech CS, IIT Madras (2020)",
        "projects": "Vector Search Service: High-performance semantic search with FastAPI and Pinecone."
    },
    {
        "id": "15",
        "name": "Missing Experience Candidate",
        "email": "candidate15@example.com",
        "phone": "+91-98765-43223",
        "experience_years": None,  # MISSING EXPERIENCE YEARS
        "skills": "Python, FastAPI, PostgreSQL, Docker, Git, OpenAI API, Hugging Face, LangChain",
        "summary": "Backend engineer with FastAPI and LLM skills. Years of experience not specified in resume.",
        "experience": """Backend Developer | StartupXYZ
- Developed FastAPI REST APIs with PostgreSQL
- Integrated Hugging Face models for text classification
- Docker containerization, Git version control
- (Employment dates not specified)""",
        "education": "B.Tech IT, Delhi Technological University",
        "projects": "ML Model Serving: FastAPI wrapper for transformer models with batching support."
    },
    {
        "id": "16",
        "name": "Missing Skills Candidate",
        "email": "candidate16@example.com",
        "phone": "+91-98765-43224",
        "experience_years": 3,
        "skills": "",  # MISSING SKILLS SECTION
        "summary": "Backend engineer with 3 years experience. Skills section not provided - only work history available.",
        "experience": """Software Engineer | CompanyABC | 2021-Present
- Worked on backend API development
- Used Python and databases
- Deployed applications with containers
- Version control with Git

Junior Developer | CompanyDEF | 2019-2021
- Assisted in web application development
- Database work and API integration""",
        "education": "B.E. Computer Science, Pune University (2019)",
        "projects": "Various internal projects involving APIs and databases."
    }
]

IRRELEVANT_CANDIDATES = [
    {
        "id": "17",
        "name": "Rajesh Kumar",
        "email": "candidate17@example.com",
        "phone": "+91-98765-43225",
        "experience_years": 5,
        "skills": "Retail Management, Inventory Control, POS Systems, Team Leadership, Customer Service, Staff Training, Sales Forecasting, Microsoft Office",
        "summary": "Retail Store Manager with 5 years experience in operations, team management, and sales. No technical/software engineering background.",
        "experience": """Store Manager | BigBazaar Retail | 2019-Present
- Managed 30+ staff across multiple departments
- Oversaw inventory worth Rs 2Cr, reduced shrinkage by 15%
- Implemented new POS system, trained team of 25
- Achieved 120% sales target for 3 consecutive quarters

Assistant Manager | Reliance Trends | 2017-2019
- Supervised floor operations, visual merchandising
- Handled customer escalations, staff scheduling""",
        "education": "MBA Retail Management, Symbiosis (2017)",
        "projects": "Store Layout Optimization: Redesigned floor plan improving customer flow and increasing average basket size by 8%."
    },
    {
        "id": "18",
        "name": "Sanjay Patel",
        "email": "candidate18@example.com",
        "phone": "+91-98765-43226",
        "experience_years": 4,
        "skills": "Civil Engineering, AutoCAD, STAAD Pro, Project Management, Site Supervision, Quantity Surveying, Construction Planning, MS Project",
        "summary": "Civil Site Engineer with 4 years in construction project management. No programming or backend development experience.",
        "experience": """Site Engineer | L&T Construction | 2020-Present
- Supervised residential project (200+ units), managed 50+ workers
- Coordinated with architects, contractors, government agencies
- Monitored quality control, safety compliance
- Prepared BOQ, rate analysis, billing certification

Junior Engineer | Shapoorji Pallonji | 2018-2020
- Assisted in high-rise commercial project
- Material testing, concrete mix design""",
        "education": "B.Tech Civil Engineering, NIT Warangal (2018)",
        "projects": "Green Building Certification: Led documentation for LEED Gold certification of 50-story commercial tower."
    },
    {
        "id": "19",
        "name": "Neha Agarwal",
        "email": "candidate19@example.com",
        "phone": "+91-98765-43227",
        "experience_years": 3,
        "skills": "Sales, Business Development, Lead Generation, CRM (Salesforce), Client Relationship Management, Negotiation, Market Research, Cold Calling",
        "summary": "Sales Executive with 3 years in B2B software sales. Strong in client-facing roles but no technical implementation experience.",
        "experience": """Senior Sales Executive | SaaS Solutions Inc | 2021-Present
- Managed Rs 5Cr annual quota, achieved 115% attainment
- Built pipeline through cold outreach, referrals, events
- Demos and presentations to C-level prospects
- Collaborated with product team on feature feedback

Business Development Associate | CloudTech | 2019-2021
- Lead qualification, appointment setting
- Market research for new vertical expansion""",
        "education": "BBA Marketing, Christ University (2019)",
        "projects": "Enterprise Deal Playbook: Created standardized sales process reducing cycle time by 30%."
    },
    {
        "id": "20",
        "name": "Karan Mehta",
        "email": "candidate20@example.com",
        "phone": "+91-98765-43228",
        "experience_years": 2,
        "skills": "Graphic Design, Adobe Photoshop, Illustrator, Figma, UI/UX Design, Branding, Typography, HTML/CSS (basic)",
        "summary": "Graphic Designer with 2 years in visual design and branding. Basic HTML/CSS only - no backend, Python, or API development experience.",
        "experience": """Graphic Designer | Creative Agency | 2022-Present
- Designed brand identities, marketing collateral for 20+ clients
- Created UI mockups in Figma for web/mobile apps
- Collaborated with developers on design handoff
- Basic HTML/CSS for landing page prototyping

Junior Designer | DesignStudio | 2021-2022
- Social media graphics, brochure design
- Learned Figma, design systems""",
        "education": "B.Des Visual Communication, NID Ahmedabad (2021)",
        "projects": "FinTech App Redesign: Complete UI/UX overhaul for mobile banking app. Improved user satisfaction score from 3.2 to 4.6."
    }
]

def create_resume(candidate: dict) -> str:
    """Generate resume content from candidate data."""
    lines = []
    lines.append(f"NAME: {candidate['name']}")

    if candidate['email']:
        lines.append(f"EMAIL: {candidate['email']}")
    else:
        lines.append("EMAIL: [NOT PROVIDED]")

    if candidate['phone']:
        lines.append(f"PHONE: {candidate['phone']}")
    else:
        lines.append("PHONE: [NOT PROVIDED]")

    if candidate['experience_years'] is not None:
        lines.append(f"EXPERIENCE: {candidate['experience_years']} years")
    else:
        lines.append("EXPERIENCE: [NOT SPECIFIED]")

    if candidate['skills']:
        lines.append(f"SKILLS: {candidate['skills']}")
    else:
        lines.append("SKILLS: [NOT PROVIDED]")

    lines.append(f"\nPROFESSIONAL SUMMARY:\n{candidate['summary']}")
    lines.append(f"\nWORK EXPERIENCE:\n{candidate['experience']}")
    lines.append(f"\nEDUCATION:\n{candidate['education']}")
    lines.append(f"\nPROJECTS:\n{candidate['projects']}")

    return "\n".join(lines)

def main():
    # Create directories
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    RESUMES_DIR.mkdir(parents=True, exist_ok=True)

    # Write job description
    job_path = SAMPLE_DIR / "job_description.txt"
    job_path.write_text(JOB_DESCRIPTION, encoding="utf-8")
    print(f"Created: {job_path}")

    # Generate all resumes
    all_candidates = STRONG_CANDIDATES + MODERATE_CANDIDATES + EDGE_CASE_CANDIDATES + IRRELEVANT_CANDIDATES

    for candidate in all_candidates:
        resume_content = create_resume(candidate)
        resume_path = RESUMES_DIR / f"resume_{candidate['id']}.txt"
        resume_path.write_text(resume_content, encoding="utf-8")
        print(f"Created: {resume_path}")

    print(f"\nDone! Generated 1 job description and {len(all_candidates)} resumes in {SAMPLE_DIR}")

if __name__ == "__main__":
    main()