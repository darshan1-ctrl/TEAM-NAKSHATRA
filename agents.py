"""
Team Nakshatra - VertechX 14.0 AI Agent Arena
Multi-Agent Resume Screening System
"""

from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from parsers import extract_text_from_file

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OpenAI = None
    OPENAI_AVAILABLE = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("nakshatra.agents")

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

SKILL_ALIASES: dict[str, set[str]] = {
    "python": {"python", "python3", "py"},
    "fastapi": {"fastapi", "fast api"},
    "flask": {"flask"},
    "django": {"django", "django rest framework", "drf"},
    "sql": {"sql", "postgresql", "postgres", "psql", "mysql", "sqlite"},
    "postgresql": {"postgresql", "postgres", "psql"},
    "mysql": {"mysql"},
    "docker": {"docker", "containerization", "containers"},
    "kubernetes": {"kubernetes", "k8s", "gke", "eks", "aks"},
    "aws": {"aws", "amazon web services"},
    "gcp": {"gcp", "google cloud", "google cloud platform"},
    "azure": {"azure", "microsoft azure"},
    "ci/cd": {"ci/cd", "cicd", "github actions", "gitlab ci", "jenkins"},
    "git": {"git", "github", "gitlab"},
    "llm": {"llm", "llms", "large language models", "openai", "hugging face", "langchain", "rag"},
    "machine learning": {"machine learning", "ml", "scikit-learn", "sklearn", "pytorch", "tensorflow"},
    "asyncio": {"asyncio", "aiohttp", "async"},
    "redis": {"redis", "celery"},
    "vector db": {"vector database", "vector databases", "pinecone", "weaviate", "qdrant", "faiss", "chroma"},
    "observability": {"prometheus", "grafana", "datadog", "observability", "monitoring"},
    "pytest": {"pytest", "unittest", "tdd"},
    "javascript": {"javascript", "js", "typescript", "ts"},
    "react": {"react", "reactjs", "react.js"},
    "node.js": {"node", "nodejs", "node.js"},
}

ALIAS_TO_CANONICAL: dict[str, str] = {}
for _canon, _aliases in SKILL_ALIASES.items():
    ALIAS_TO_CANONICAL[_canon.lower()] = _canon
    for _a in _aliases:
        ALIAS_TO_CANONICAL[_a.lower()] = _canon

IRRELEVANT_DOMAIN_KEYWORDS: set[str] = {
    "cashier", "retail", "store clerk", "barista", "waiter", "chef", "sales associate",
    "telemarketing", "cold calling", "civil engineer", "surveying", "masonry", "plumbing",
    "real estate agent", "receptionist", "data entry typist",
}

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_REGEX = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")


@dataclass
class CandidateProfile:
    file_name: str
    name: str
    email: str
    phone: str
    education: list[str]
    experience_years: float
    skills: list[str]
    roles_summary: str
    missing_info_flags: list[str] = field(default_factory=list)
    raw_text: str = ""


def _canonicalize_skill(text_or_skill: str) -> str | None:
    cleaned = re.sub(r"\s+", " ", text_or_skill.strip().lower())
    return ALIAS_TO_CANONICAL.get(cleaned)


def _extract_skills_from_text(text: str) -> list[str]:
    found: set[str] = set()
    lower = text.lower()
    for canon, aliases in SKILL_ALIASES.items():
        candidates = set(aliases) | {canon}
        for alias in candidates:
            pattern = r"(?<!\w)" + re.escape(alias.lower()) + r"(?!\w)"
            if re.search(pattern, lower):
                found.add(canon)
                break
    return sorted(found)


def _extract_experience_years(text: str) -> float:
    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?(?:\s+of)?\s+(?:experience|exp)",
        r"experience\s*(?:of|:)?\s*(\d+(?:\.\d+)?)\s*\+?\s*years?",
        r"(\d+(?:\.\d+)?)\s*yrs?",
    ]
    vals: list[float] = []
    for pat in patterns:
        for m in re.findall(pat, text, flags=re.IGNORECASE):
            try:
                vals.append(float(m))
            except ValueError:
                pass
    return round(max(vals), 1) if vals else 0.0


def _extract_education(text: str) -> list[str]:
    patterns = [
        r"\b(ph\.?d|doctorate)\b",
        r"\b(m\.?tech|m\.?s\.?|master of technology|master of science|mca|mba)\b",
        r"\b(b\.?tech|b\.?e\.?|b\.?s\.?|bachelor of technology|bachelor of engineering|bca)\b",
    ]
    found: list[str] = []
    for pat in patterns:
        for m in re.findall(pat, text, flags=re.IGNORECASE):
            label = m.strip().upper()
            if label not in found:
                found.append(label)
    return found


def _extract_name(text: str, fallback_file_name: str) -> str:
    for line in text.splitlines()[:8]:
        clean = line.strip()
        if not clean or len(clean) > 60:
            continue
        if re.search(r"@|http|linkedin|github|resume|curriculum|phone|email|\d{4}", clean, re.I):
            continue
        words = clean.split()
        if 1 <= len(words) <= 4 and all(w[0].isalpha() for w in words):
            return clean.title() if clean.isupper() else clean
    stem = Path(fallback_file_name).stem.replace("_", " ").replace("-", " ").strip()
    return stem.title() if stem else "Unknown Candidate"


def _parse_jd_requirements(jd_text: str) -> tuple[list[str], list[str], float]:
    lower = jd_text.lower()
    req_section = lower
    pref_section = ""

    pref_match = re.search(r"preferred\s+skills?\s*:?(.*)", lower, flags=re.S | re.I)
    if pref_match:
        pref_section = pref_match.group(1)
        req_section = lower[: pref_match.start()]

    req_skills = _extract_skills_from_text(req_section)
    if not req_skills:
        req_skills = _extract_skills_from_text(lower)

    pref_skills = [s for s in _extract_skills_from_text(pref_section) if s not in req_skills]

    min_exp = 0.0
    exp_match = re.search(r"(\d+(?:\.\d+)?)\s*[-–to]+\s*(\d+(?:\.\d+)?)\s*years?", lower)
    if exp_match:
        min_exp = float(exp_match.group(1))
    else:
        single_exp = re.search(r"(?:at least|minimum|min\.?)?\s*(\d+(?:\.\d+)?)\+?\s*years?", lower)
        if single_exp:
            min_exp = float(single_exp.group(1))

    return req_skills, pref_skills, min_exp


class ExtractorAgent:
    def __init__(self, use_openai: bool = False):
        api_key = os.getenv("OPENAI_API_KEY")
        self.use_openai = bool(use_openai and OPENAI_AVAILABLE and OpenAI is not None and api_key)
        self.client = OpenAI(api_key=api_key) if self.use_openai else None

    def extract(self, file_name: str, file_bytes: bytes, trace: list[str]) -> CandidateProfile:
        trace.append(f"[EXTRACTOR AGENT] Reading file '{file_name}'...")
        try:
            text = extract_text_from_file(file_name, file_bytes)
        except Exception as exc:
            trace.append(f"[EXTRACTOR AGENT] Parse error on '{file_name}': {exc} (using empty fallback)")
            text = ""

        if not text or len(text.strip()) < 20:
            profile = CandidateProfile(
                file_name=file_name,
                name=_extract_name("", file_name),
                email="N/A",
                phone="N/A",
                education=[],
                experience_years=0.0,
                skills=[],
                roles_summary="Insufficient resume text extracted.",
                missing_info_flags=["email", "phone", "education", "experience", "skills"],
                raw_text=text,
            )
            trace.append(f"[EXTRACTOR AGENT] Extracted '{profile.name}' with missing fields: {profile.missing_info_flags}")
            return profile

        email_m = EMAIL_REGEX.search(text)
        phone_m = PHONE_REGEX.search(text)
        name = _extract_name(text, file_name)
        email = email_m.group(0) if email_m else "N/A"
        phone = phone_m.group(0) if phone_m else "N/A"
        education = _extract_education(text)
        exp_years = _extract_experience_years(text)
        skills = _extract_skills_from_text(text)

        if self.use_openai and self.client is not None:
            try:
                resp = self.client.chat.completions.create(
                    model="gpt-4o-mini",
                    temperature=0,
                    max_tokens=600,
                    response_format={"type": "json_object"},
                    messages=[
                        {
                            "role": "system",
                            "content": "Extract candidate details as JSON with keys: name, email, phone, experience_years, skills (list), education (list), summary.",
                        },
                        {"role": "user", "content": text[:3500]},
                    ],
                )
                data = json.loads(resp.choices[0].message.content or "{}")
                if isinstance(data.get("name"), str) and data["name"].strip():
                    name = data["name"].strip()
                if isinstance(data.get("email"), str) and "@" in data["email"]:
                    email = data["email"].strip()
                if isinstance(data.get("phone"), str) and data["phone"].strip():
                    phone = data["phone"].strip()
                if isinstance(data.get("experience_years"), (int, float)):
                    exp_years = float(data["experience_years"])
                if isinstance(data.get("skills"), list):
                    llm_skills = {_canonicalize_skill(s) or s.strip().lower() for s in data["skills"] if isinstance(s, str) and s.strip()}
                    skills = sorted(set(skills) | llm_skills)
                if isinstance(data.get("education"), list):
                    education = [str(e) for e in data["education"] if str(e).strip()] or education
                summary = str(data.get("summary") or text[:350]).strip()
            except Exception as exc:
                trace.append(f"[EXTRACTOR AGENT] OpenAI fallback triggered for '{name}': {exc}")
                summary = re.sub(r"\s+", " ", text[:350]).strip()
        else:
            summary = re.sub(r"\s+", " ", text[:350]).strip()

        missing_flags: list[str] = []
        if email == "N/A":
            missing_flags.append("email")
        if phone == "N/A":
            missing_flags.append("phone")
        if not education:
            missing_flags.append("education")
        if exp_years <= 0:
            missing_flags.append("experience_years")
        if not skills:
            missing_flags.append("skills")

        profile = CandidateProfile(
            file_name=file_name,
            name=name,
            email=email,
            phone=phone,
            education=education,
            experience_years=exp_years,
            skills=skills,
            roles_summary=summary,
            missing_info_flags=missing_flags,
            raw_text=text,
        )
        trace.append(
            f"[EXTRACTOR AGENT] '{profile.name}' -> skills={len(skills)}, exp={exp_years}y, missing={missing_flags or 'none'}"
        )
        return profile


class SkillMatcherAgent:
    def evaluate(
        self,
        profile: CandidateProfile,
        req_skills: list[str],
        pref_skills: list[str],
        min_exp: float,
        trace: list[str],
    ) -> dict[str, Any]:
        trace.append(f"[MATCHER AGENT] Matching skills for '{profile.name}'...")
        cand_set = {s.lower() for s in profile.skills}
        req_set = {s.lower() for s in req_skills}
        pref_set = {s.lower() for s in pref_skills}

        matched_req = sorted(cand_set & req_set)
        matched_pref = sorted(cand_set & pref_set)
        matched_all = sorted(set(matched_req) | set(matched_pref))

        req_ratio = (len(matched_req) / len(req_set)) if req_set else 0.5
        pref_ratio = (len(matched_pref) / len(pref_set)) if pref_set else 0.5

        if min_exp > 0:
            exp_ratio = min(1.0, profile.experience_years / min_exp)
        else:
            exp_ratio = 1.0 if profile.experience_years > 0 else 0.5

        lower_text = (profile.roles_summary + " " + profile.raw_text[:1500]).lower()
        irrelevant_hits = [kw for kw in IRRELEVANT_DOMAIN_KEYWORDS if kw in lower_text]
        irrelevant_exp = bool(irrelevant_hits and len(matched_req) == 0)

        missing_penalty = min(15.0, len(profile.missing_info_flags) * 3.0)
        irrelevant_penalty = 25.0 if irrelevant_exp else (10.0 if irrelevant_hits else 0.0)

        raw_score = (req_ratio * 60.0) + (pref_ratio * 20.0) + (exp_ratio * 20.0) - missing_penalty - irrelevant_penalty
        score = round(max(0.0, min(100.0, raw_score)), 1)

        trace.append(
            f"[MATCHER AGENT] '{profile.name}' score={score}/100 | matched={matched_all} | irrelevant={irrelevant_exp}"
        )
        return {
            "name": profile.name,
            "email": profile.email,
            "phone": profile.phone,
            "file_name": profile.file_name,
            "experience_years": profile.experience_years,
            "education": profile.education,
            "skills": profile.skills,
            "matched_skills": matched_all,
            "matched_required": matched_req,
            "matched_preferred": matched_pref,
            "missing_info_flags": profile.missing_info_flags,
            "irrelevant_experience": irrelevant_exp,
            "irrelevant_keywords": irrelevant_hits,
            "roles_summary": profile.roles_summary,
            "score": score,
        }


class RankingAgent:
    def rank(self, evaluated: list[dict[str, Any]], cutoff_score: float, trace: list[str]) -> list[dict[str, Any]]:
        trace.append(f"[RANKING AGENT] Ranking {len(evaluated)} candidates (cutoff={cutoff_score})...")
        ordered = sorted(
            evaluated,
            key=lambda item: (
                item.get("score", 0.0),
                len(item.get("matched_required", [])),
                item.get("experience_years", 0.0),
                item.get("name", ""),
            ),
            reverse=True,
        )
        for idx, item in enumerate(ordered, start=1):
            item["rank"] = idx
            item["selected"] = item.get("score", 0.0) >= cutoff_score
        top_names = [f"#{r['rank']} {r['name']} ({r['score']})" for r in ordered[:3]]
        trace.append(f"[RANKING AGENT] Top candidates: {', '.join(top_names) if top_names else 'none'}")
        return ordered


class ReportAgent:
    def build_reports(
        self,
        ranked_candidates: list[dict[str, Any]],
        job_title: str,
        cutoff_score: float,
        trace: list[str],
    ) -> dict[str, str]:
        trace.append(f"[REPORT & EMAIL AGENT] Generating evaluation reports for {len(ranked_candidates)} candidates...")
        reports: dict[str, str] = {}
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for cand in ranked_candidates:
            name = cand.get("name", "Unknown")
            status = "SELECTED" if cand.get("score", 0.0) >= cutoff_score else "NOT SELECTED"
            matched = ", ".join(cand.get("matched_skills", [])) or "None"
            missing = ", ".join(cand.get("missing_info_flags", [])) or "None"
            irrelevant = "Yes" if cand.get("irrelevant_experience") else "No"

            report_text = (
                f"<b>Role:</b> {job_title} | <b>Rank:</b> #{cand.get('rank')} | <b>Score:</b> {cand.get('score')}/100 | <b>Status:</b> {status}<br>"
                f"<b>Contact:</b> {cand.get('email', 'N/A')} | {cand.get('phone', 'N/A')}<br>"
                f"<b>Experience:</b> {cand.get('experience_years', 0.0)} years | <b>Education:</b> {', '.join(cand.get('education', [])) or 'N/A'}<br>"
                f"<b>Matched Skills:</b> {matched}<br>"
                f"<b>Missing Info Flags:</b> {missing}<br>"
                f"<b>Irrelevant Experience:</b> {irrelevant}<br>"
                f"<b>Summary:</b> {cand.get('roles_summary', '')}"
            )
            key = f"#{cand.get('rank')} — {name}"
            reports[key] = report_text

            safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", name).lower()
            out_file = OUTPUT_DIR / f"report_{cand.get('rank')}_{safe_name}.txt"
            out_file.write_text(
                f"Generated: {timestamp}\nCandidate: {name}\nRank: #{cand.get('rank')}\nScore: {cand.get('score')}/100\n"
                f"Status: {status}\nMatched Skills: {matched}\nMissing Info: {missing}\nIrrelevant Experience: {irrelevant}\n\n"
                f"Summary:\n{cand.get('roles_summary', '')}\n",
                encoding="utf-8",
            )

        trace.append(f"[REPORT & EMAIL AGENT] Saved {len(reports)} reports to '{OUTPUT_DIR}/'.")
        return reports


def run_screening_pipeline(
    uploaded_files: list[Any],
    job_description: str,
    job_title: str = "Python & AI Engineer",
    cutoff_score: float = 60.0,
) -> tuple[list[dict[str, Any]], list[str], dict[str, str]]:
    trace: list[str] = []
    req_skills, pref_skills, min_exp = _parse_jd_requirements(job_description)
    trace.append(
        f"[PLAN] Parsed JD '{job_title}': required={req_skills}, preferred={pref_skills}, min_exp={min_exp}y"
    )

    extractor = ExtractorAgent(use_openai=bool(os.getenv("OPENAI_API_KEY")))
    matcher = SkillMatcherAgent()
    ranker = RankingAgent()
    reporter = ReportAgent()

    evaluated: list[dict[str, Any]] = []
    for f in uploaded_files[:20]:
        file_name = getattr(f, "name", "resume.txt")
        file_bytes = f.getvalue() if hasattr(f, "getvalue") else f.read()
        profile = extractor.extract(file_name, file_bytes, trace)
        match_data = matcher.evaluate(profile, req_skills, pref_skills, min_exp, trace)
        evaluated.append(match_data)

    ranked = ranker.rank(evaluated, float(cutoff_score), trace)
    reports = reporter.build_reports(ranked, job_title, float(cutoff_score), trace)
    return ranked, trace, reports


def send_selection_emails(
    selected_candidates: list[dict[str, Any]],
    job_title: str = "Python & AI Engineer",
    cutoff_score: float = 60.0,
) -> list[dict[str, Any]]:
    log_path = OUTPUT_DIR / "email_dispatch_log.json"
    existing_logs: list[dict[str, Any]] = []
    if log_path.exists():
        try:
            existing_logs = json.loads(log_path.read_text(encoding="utf-8"))
        except Exception:
            existing_logs = []

    dispatched: list[dict[str, Any]] = []
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for cand in selected_candidates:
        recipient = cand.get("email") if cand.get("email") not in (None, "", "N/A") else "sample.candidate@example.com"
        entry = {
            "Timestamp": now_str,
            "Candidate": cand.get("name", "Unknown"),
            "Recipient Email": recipient,
            "Role": job_title,
            "Score": f"{cand.get('score', 0)}/100",
            "Cutoff": cutoff_score,
            "Status": "Sent (Sample Mode)",
        }
        dispatched.append(entry)
        existing_logs.append(entry)
        logger.info("[REPORT & EMAIL AGENT] Dispatched selection email to %s (%s)", cand.get("name"), recipient)

    log_path.write_text(json.dumps(existing_logs, indent=2), encoding="utf-8")
    return dispatched