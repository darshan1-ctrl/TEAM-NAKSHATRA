"""
Team Nakshatra - VertechX 14.0 AI Agent Arena
Multi-Agent Resume Screening System

Agents:
- ExtractorAgent: Extracts structured candidate information from resumes
- SkillMatcherAgent: Matches candidate skills against job requirements
- RankingAgent: Ranks candidates by match score with deterministic tie-breakers
- ReportAgent: Generates evaluation reports (JSON + Markdown)
"""

import hashlib
import json
import logging
import os
import re
from dataclasses import asdict, dataclass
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

# =============================================================================
# SKILL ALIAS MAP - canonical skill name -> set of aliases
# =============================================================================
SKILL_ALIASES: dict[str, set[str]] = {
    "javascript": {"js", "javascript", "ecmascript", "es6", "es2015", "es2016", "es2017", "es2018", "es2019", "es2020", "es2021", "es2022", "es2023"},
    "typescript": {"ts", "typescript"},
    "python": {"python", "py", "python3"},
    "java": {"java"},
    "go": {"go", "golang"},
    "sql": {"sql"},
    "html": {"html", "html5"},
    "css": {"css", "css3"},
    "ui/ux": {"ui", "ux", "ui/ux", "user interface", "user experience"},
    "machine learning": {"ml", "machine learning", "machinelearning", "m.l.", "m.l"},
    "deep learning": {"dl", "deep learning", "deeplearning"},
    "natural language processing": {"nlp", "natural language processing", "natural-language-processing"},
    "computer vision": {"cv", "computer vision", "computer-vision"},
    "postgresql": {"postgres", "postgresql", "psql", "postgre"},
    "mysql": {"mysql", "my sql"},
    "mongodb": {"mongo", "mongodb", "mongo db"},
    "redis": {"redis"},
    "elasticsearch": {"elastic", "elasticsearch", "elastic search"},
    "docker": {"docker", "containerization", "containers"},
    "kubernetes": {"k8s", "kubernetes", "kube"},
    "amazon web services": {"aws", "amazon web services", "amazon-web-services"},
    "google cloud platform": {"gcp", "google cloud", "google cloud platform", "google-cloud-platform"},
    "microsoft azure": {"azure", "microsoft azure", "ms azure"},
    "continuous integration": {"ci", "ci/cd", "cicd", "continuous integration", "continuous delivery", "continuous deployment"},
    "github actions": {"github actions", "gh actions", "github-actions"},
    "gitlab ci": {"gitlab ci", "gitlab-ci", "gitlab pipeline"},
    "jenkins": {"jenkins"},
    "terraform": {"terraform", "tf", "iac", "infrastructure as code"},
    "ansible": {"ansible"},
    "react": {"react", "reactjs", "react.js"},
    "react native": {"react native", "react-native"},
    "flutter": {"flutter"},
    "swift": {"swift"},
    "kotlin": {"kotlin"},
    "vue": {"vue", "vuejs", "vue.js"},
    "angular": {"angular", "angularjs", "angular.js", "ng"},
    "next.js": {"nextjs", "next.js", "next"},
    "node.js": {"node", "nodejs", "node.js"},
    "express": {"express", "expressjs", "express.js"},
    "django": {"django"},
    "flask": {"flask"},
    "fastapi": {"fastapi", "fast api"},
    "spring boot": {"spring boot", "springboot", "spring"},
    "graphql": {"graphql", "graph ql"},
    "rest api": {"rest", "rest api", "restful", "restful api"},
    "grpc": {"grpc", "g rpc"},
    "microservices": {"microservices", "micro services", "microservice"},
    "serverless": {"serverless", "lambda", "aws lambda", "cloud functions"},
    "kafka": {"kafka", "apache kafka"},
    "rabbitmq": {"rabbitmq", "rabbit mq"},
    "pulsar": {"pulsar", "apache pulsar"},
    "tensorflow": {"tensorflow", "tf"},
    "pytorch": {"pytorch", "torch"},
    "scikit-learn": {"sklearn", "scikit-learn", "scikit learn", "scikit"},
    "pandas": {"pandas", "pd"},
    "numpy": {"numpy", "np"},
    "apache spark": {"spark", "apache spark", "pyspark"},
    "apache airflow": {"airflow", "apache airflow"},
    "dbt": {"dbt", "data build tool"},
    "snowflake": {"snowflake"},
    "bigquery": {"bigquery", "big query"},
    "redshift": {"redshift", "amazon redshift"},
    "tableau": {"tableau"},
    "power bi": {"power bi", "powerbi", "power-bi"},
    "looker": {"looker"},
    "unit testing": {"unit testing", "unit test", "unit-tests"},
    "integration testing": {"integration testing", "integration test", "integration-tests"},
    "end-to-end testing": {"e2e testing", "e2e test", "end-to-end testing", "end to end testing"},
    "jest": {"jest"},
    "pytest": {"pytest", "py test"},
    "cypress": {"cypress"},
    "selenium": {"selenium"},
    "oauth": {"oauth", "oauth2", "oauth 2.0", "oauth 2"},
    "jwt": {"jwt", "json web token", "json-web-token"},
    "openid connect": {"openid connect", "oidc", "openid"},
    "system design": {"system design", "system-design", "architecture", "software architecture"},
    "design patterns": {"design patterns", "design-patterns", "patterns"},
    "clean code": {"clean code", "clean-code"},
    "refactoring": {"refactoring", "refactor"},
    "code review": {"code review", "code-review", "pr review", "pull request review"},
    "mentoring": {"mentoring", "mentor", "coaching"},
    "leadership": {"leadership", "team lead", "tech lead", "technical lead"},
    "project management": {"project management", "project-management", "pm"},
    "product management": {"product management", "product-management", "product manager"},
    "stakeholder management": {"stakeholder management", "stakeholder-management"},
    "communication": {"communication", "communications"},
    "problem solving": {"problem solving", "problem-solving", "problem solving skills"},
    "algorithms": {"algorithms", "algo", "algorithmic"},
    "data structures": {"data structures", "data-structures", "ds"},
    "competitive programming": {"competitive programming", "competitive-programming", "cp", "coding competitions"},
    "linux": {"linux", "unix", "ubuntu", "centos", "debian", "red hat", "rhel"},
    "bash": {"bash", "shell", "shell scripting", "sh", "zsh"},
    "powershell": {"powershell", "ps1", "windows powershell"},
    "networking": {"networking", "network", "tcp/ip", "tcp ip", "http", "https", "websockets", "web sockets"},
    "event sourcing": {"event sourcing", "event-sourcing"},
    "cqrs": {"cqrs", "command query responsibility segregation"},
    "domain driven design": {"domain driven design", "domain-driven-design", "ddd"},
    "hexagonal architecture": {"hexagonal architecture", "hexagonal-architecture", "ports and adapters"},
    "clean architecture": {"clean architecture", "clean-architecture"},
    "observability": {"observability", "monitoring", "logging", "telemetry"},
    "prometheus": {"prometheus"},
    "grafana": {"grafana"},
    "datadog": {"datadog", "data dog"},
    "new relic": {"new relic", "newrelic"},
    "sentry": {"sentry"},
    "elk stack": {"elk", "elk stack", "elastic logstash kibana"},
    "efk stack": {"efk", "efk stack", "elastic fluentd kibana"},
    "distributed tracing": {"distributed tracing", "distributed-tracing", "tracing"},
    "jaeger": {"jaeger"},
    "zipkin": {"zipkin"},
    "service mesh": {"service mesh", "service-mesh", "istio", "linkerd"},
    "consul": {"consul", "hashicorp consul"},
    "vault": {"vault", "hashicorp vault"},
    "nomad": {"nomad", "hashicorp nomad"},
    "packer": {"packer", "hashicorp packer"},
    "vagrant": {"vagrant", "hashicorp vagrant"},
    "helm": {"helm"},
    "argocd": {"argocd", "argo cd"},
    "flux": {"flux", "fluxcd", "flux cd"},
    "gitops": {"gitops", "git ops"},
    "devops": {"devops", "dev ops"},
    "site reliability engineering": {"sre", "site reliability engineering", "site-reliability-engineering"},
    "platform engineering": {"platform engineering", "platform-engineering"},
}

ALIAS_TO_CANONICAL: dict[str, str] = {}
for _canonical, _aliases in SKILL_ALIASES.items():
    ALIAS_TO_CANONICAL[_canonical.lower()] = _canonical
    for _alias in _aliases:
        ALIAS_TO_CANONICAL[_alias.lower()] = _canonical

COMMON_SKILLS: set[str] = set(SKILL_ALIASES.keys())

DEGREE_PATTERNS = [
    r"\b(ph\.?d|doctorate|doctor of philosophy)\b",
    r"\b(m\.?s\.?|m\.?tech|master of science|master of technology|master's)\b",
    r"\b(b\.?s\.?|b\.?tech|bachelor of science|bachelor of technology|bachelor's)\b",
    r"\b(m\.?b\.?a|master of business administration)\b",
    r"\b(m\.?c\.?a|master of computer applications)\b",
    r"\b(b\.?c\.?a|bachelor of computer applications)\b",
    r"\b(diploma|associate degree)\b",
]

EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_REGEX = re.compile(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")


def _normalize_skill(skill: str) -> str:
    """Normalize a skill string: lowercase, strip, keep skill punctuation."""
    cleaned = skill.strip().lower()
    cleaned = re.sub(r"[^\w\s\+\#\./-]", "", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


def _canonicalize_skill(skill: str) -> str | None:
    """Map a skill or alias to its canonical skill name, or None if unrecognized."""
    norm = _normalize_skill(skill)
    return ALIAS_TO_CANONICAL.get(norm)


def _extract_skills_from_text(text: str) -> list[str]:
    """Extract canonical skills from text using known aliases and word boundaries."""
    found: set[str] = set()
    text_lower = text.lower()

    for canonical, aliases in SKILL_ALIASES.items():
        candidates = set(aliases) | {canonical}
        for alias in candidates:
            pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"
            if re.search(pattern, text_lower):
                found.add(canonical)
                break

    return sorted(found)


def _extract_education(text: str) -> list[str]:
    found: list[str] = []
    for pattern in DEGREE_PATTERNS:
        for match in re.findall(pattern, text, re.IGNORECASE):
            clean = match.strip().title()
            if clean not in found:
                found.append(clean)
    return found


def _extract_experience_years(text: str) -> float:
    patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*years?(?:\s+of)?\s+experience",
        r"experience\s*(?:of|:)?\s*(\d+(?:\.\d+)?)\s*\+?\s*years?",
        r"over\s+(\d+(?:\.\d+)?)\s*years?",
        r"(\d+(?:\.\d+)?)\s*yrs?",
    ]
    years: list[float] = []
    for pattern in patterns:
        for match in re.findall(pattern, text, re.IGNORECASE):
            try:
                years.append(float(match))
            except ValueError:
                pass
    if years:
        return max(years)

    date_ranges = re.findall(
        r"\b(20\d{2}|19\d{2})\s*[-–—]\s*(20\d{2}|19\d{2}|present|current)\b",
        text,
        re.IGNORECASE,
    )
    if date_ranges:
        current_year = datetime.now().year
        intervals: list[tuple[int, int]] = []
        for start, end in date_ranges:
            s = int(start)
            e = current_year if end.lower() in ("present", "current") else int(end)
            if e > s:
                intervals.append((s, e))
        if intervals:
            # Merge overlapping year spans to avoid double-counting parallel roles
            intervals.sort()
            merged: list[list[int]] = [[intervals[0][0], intervals[0][1]]]
            for start, end in intervals[1:]:
                if start <= merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], end)
                else:
                    merged.append([start, end])
            total = sum(end - start for start, end in merged)
            if total > 0:
                return round(float(total), 1)
    return 0.0


def _extract_name(text: str) -> str | None:
    lines = text.strip().splitlines()
    for line in lines[:10]:
        candidate = line.strip()
        if 2 < len(candidate) < 60:
            if re.search(r"@|\d{3}|http|linkedin|github|resume|curriculum", candidate, re.IGNORECASE):
                continue
            if candidate.isupper():
                continue
            words = candidate.split()
            if 1 <= len(words) <= 4 and all(w[0].isupper() for w in words if w):
                return candidate
    return None


def _extract_roles_summary(text: str, max_chars: int = 500) -> str:
    exp_section = ""
    markers = ["experience", "employment", "work history", "professional experience", "career"]
    text_lower = text.lower()
    for marker in markers:
        idx = text_lower.find(marker)
        if idx != -1:
            exp_section = text[idx : idx + 2000]
            break
    if not exp_section:
        exp_section = text[:2000]
    exp_section = re.sub(r"\s+", " ", exp_section).strip()
    return exp_section[:max_chars]


@dataclass
class ExtractorResult:
    name: str | None
    email: str | None
    phone: str | None
    education: list[str]
    experience_years: float
    skills: list[str]
    roles_summary: str
    missing_fields: list[str]
    raw_text_length: int
    extraction_method: str = "heuristic"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class MatcherResult:
    candidate_name: str
    matched_required: list[str]
    matched_preferred: list[str]
    missing_required: list[str]
    missing_preferred: list[str]
    precision: float
    recall: float
    f1_score: float
    experience_match: bool
    irrelevant_experience: bool
    irrelevant_reason: str
    total_score: float
    scoring_breakdown: dict[str, float]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RankedCandidate:
    rank: int
    candidate_name: str
    email: str | None
    total_score: float
    matched_required_count: int
    experience_years: float
    selected: bool
    selection_reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ExtractorAgent:
    def __init__(self, use_openai: bool = False):
        api_key = os.getenv("OPENAI_API_KEY")
        self.use_openai = bool(use_openai and OPENAI_AVAILABLE and OpenAI is not None and api_key)
        self.client = OpenAI(api_key=api_key) if self.use_openai else None
        logger.info("[EXTRACTOR AGENT] Initialized (OpenAI: %s)", self.use_openai)

    def extract(self, file_name: str, file_bytes: bytes) -> ExtractorResult:
        logger.info("[EXTRACTOR AGENT] Processing: %s", file_name)
        try:
            text = extract_text_from_file(file_name, file_bytes)
        except Exception as exc:
            logger.error("[EXTRACTOR AGENT] Failed to extract text from %s: %s", file_name, exc)
            text = ""

        if not text or len(text.strip()) < 50:
            logger.warning("[EXTRACTOR AGENT] Insufficient text extracted from %s", file_name)
            return ExtractorResult(
                name=None,
                email=None,
                phone=None,
                education=[],
                experience_years=0.0,
                skills=[],
                roles_summary="",
                missing_fields=["name", "email", "phone", "education", "experience_years", "skills"],
                raw_text_length=len(text),
                extraction_method="failed",
            )

        if self.use_openai and self.client is not None:
            result = self._extract_with_openai(text)
        else:
            result = self._extract_heuristic(text)

        missing: list[str] = []
        if not result.name:
            missing.append("name")
        if not result.email:
            missing.append("email")
        if not result.phone:
            missing.append("phone")
        if not result.education:
            missing.append("education")
        if result.experience_years <= 0:
            missing.append("experience_years")
        if not result.skills:
            missing.append("skills")

        result.missing_fields = missing
        logger.info("[EXTRACTOR AGENT] Completed: %s | Missing: %s", result.name or "Unknown", missing)
        return result

    def _extract_heuristic(self, text: str) -> ExtractorResult:
        email_match = EMAIL_REGEX.search(text)
        phone_match = PHONE_REGEX.search(text)
        return ExtractorResult(
            name=_extract_name(text),
            email=email_match.group(0) if email_match else None,
            phone=phone_match.group(0) if phone_match else None,
            education=_extract_education(text),
            experience_years=_extract_experience_years(text),
            skills=_extract_skills_from_text(text),
            roles_summary=_extract_roles_summary(text),
            missing_fields=[],
            raw_text_length=len(text),
            extraction_method="heuristic",
        )

    def _extract_with_openai(self, text: str) -> ExtractorResult:
        prompt = f"""
Extract structured information from this resume. Return ONLY valid JSON with these fields:
- name (string or null)
- email (string or null)
- phone (string or null)
- education (array of strings)
- experience_years (float)
- skills (array of strings)
- roles_summary (string, max 500 chars)

Resume text:
{text[:4000]}
"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=800,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            data = json.loads(content)
            raw_skills = data.get("skills", [])
            canonical_skills = sorted({
                c for s in raw_skills if isinstance(s, str) and (c := _canonicalize_skill(s)) is not None
            })
            return ExtractorResult(
                name=data.get("name"),
                email=data.get("email"),
                phone=data.get("phone"),
                education=data.get("education", []),
                experience_years=float(data.get("experience_years", 0) or 0),
                skills=canonical_skills,
                roles_summary=str(data.get("roles_summary", ""))[:500],
                missing_fields=[],
                raw_text_length=len(text),
                extraction_method="openai",
            )
        except Exception as exc:
            logger.warning("[EXTRACTOR AGENT] OpenAI failed, falling back to heuristic: %s", exc)
            return self._extract_heuristic(text)


class SkillMatcherAgent:
    DOMAIN_SKILLS: dict[str, set[str]] = {
        "backend": {
            "python", "java", "go", "node.js", "sql", "postgresql", "mongodb",
            "redis", "docker", "kubernetes", "amazon web services", "microservices",
            "rest api", "graphql", "kafka", "rabbitmq",
        },
        "frontend": {
            "javascript", "typescript", "react", "vue", "angular", "next.js",
            "html", "css", "jest", "cypress", "ui/ux",
        },
        "fullstack": {
            "python", "javascript", "typescript", "react", "node.js", "sql",
            "docker", "amazon web services", "rest api", "graphql",
        },
        "data": {
            "python", "sql", "pandas", "numpy", "apache spark", "apache airflow",
            "dbt", "snowflake", "bigquery", "tableau", "machine learning",
            "tensorflow", "pytorch",
        },
        "devops": {
            "docker", "kubernetes", "amazon web services", "microsoft azure",
            "google cloud platform", "terraform", "ansible", "jenkins",
            "github actions", "gitlab ci", "prometheus", "grafana", "helm", "argocd",
        },
        "mobile": {
            "swift", "kotlin", "react native", "flutter",
        },
        "security": {
            "oauth", "jwt", "openid connect",
        },
        "qa": {
            "selenium", "cypress", "pytest", "jest", "end-to-end testing", "unit testing",
        },
    }

    def __init__(self, use_openai: bool = False):
        api_key = os.getenv("OPENAI_API_KEY")
        self.use_openai = bool(use_openai and OPENAI_AVAILABLE and OpenAI is not None and api_key)
        self.client = OpenAI(api_key=api_key) if self.use_openai else None
        logger.info("[MATCHER AGENT] Initialized (OpenAI: %s)", self.use_openai)

    def parse_job_description(self, jd_text: str) -> dict[str, Any]:
        logger.info("[MATCHER AGENT] Parsing Job Description")
        if self.use_openai and self.client is not None:
            return self._parse_jd_openai(jd_text)
        return self._parse_jd_heuristic(jd_text)

    def _parse_jd_heuristic(self, jd_text: str) -> dict[str, Any]:
        jd_lower = jd_text.lower()
        required_skills: list[str] = []
        preferred_skills: list[str] = []
        current_section: str | None = None

        for line in jd_text.splitlines():
            line_lower = line.lower().strip()
            if "required" in line_lower and ("skill" in line_lower or "qualification" in line_lower):
                current_section = "required"
                continue
            if "preferred" in line_lower and ("skill" in line_lower or "qualification" in line_lower):
                current_section = "preferred"
                continue
            if "nice to have" in line_lower or "bonus" in line_lower:
                current_section = "preferred"
                continue
            if line_lower.startswith(("responsibilit", "duties", "about", "benefit", "we offer")):
                current_section = None
                continue

            if current_section and line.strip():
                skills_in_line = _extract_skills_from_text(line)
                if current_section == "required":
                    required_skills.extend(skills_in_line)
                else:
                    preferred_skills.extend(skills_in_line)

        if not required_skills:
            required_skills = _extract_skills_from_text(jd_text)[:15]
        if not preferred_skills:
            all_skills = _extract_skills_from_text(jd_text)
            preferred_skills = [s for s in all_skills if s not in required_skills][:10]

        min_exp_match = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*years?(?:\s+of)?\s+experience", jd_lower)
        min_experience = float(min_exp_match.group(1)) if min_exp_match else 0.0

        domain_keywords = {
            "backend": ["backend", "api", "server", "database", "microservice", "distributed system"],
            "frontend": ["frontend", "ui", "ux", "react", "vue", "angular", "css", "html"],
            "fullstack": ["fullstack", "full stack", "end-to-end", "both frontend and backend"],
            "data": ["data science", "machine learning", "analytics", "pipeline", "etl", "warehouse"],
            "devops": ["devops", "infrastructure", "cloud", "kubernetes", "docker", "ci/cd", "terraform"],
            "mobile": ["mobile", "ios", "android", "react native", "flutter", "swift", "kotlin"],
            "security": ["security", "penetration", "vulnerability", "compliance", "encryption"],
            "qa": ["qa", "quality assurance", "testing", "automation", "selenium", "cypress"],
        }
        target_domain = "general"
        for domain, keywords in domain_keywords.items():
            if any(k in jd_lower for k in keywords):
                target_domain = domain
                break

        return {
            "required_skills": list(dict.fromkeys(required_skills)),
            "preferred_skills": list(dict.fromkeys(preferred_skills)),
            "min_experience": min_experience,
            "target_domain": target_domain,
            "raw_jd": jd_text[:2000],
        }

    def _parse_jd_openai(self, jd_text: str) -> dict[str, Any]:
        prompt = f"""
Parse this job description and extract structured requirements. Return ONLY valid JSON:
- required_skills (array of strings)
- preferred_skills (array of strings)
- min_experience (float, years)
- target_domain (string: backend, frontend, fullstack, data, devops, mobile, security, qa, general)

Job Description:
{jd_text[:3000]}
"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=600,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            data = json.loads(content)
            req = sorted({
                c for s in data.get("required_skills", [])
                if isinstance(s, str) and (c := _canonicalize_skill(s)) is not None
            })
            pref = sorted({
                c for s in data.get("preferred_skills", [])
                if isinstance(s, str) and (c := _canonicalize_skill(s)) is not None and c not in req
            })
            return {
                "required_skills": req,
                "preferred_skills": pref,
                "min_experience": float(data.get("min_experience", 0) or 0),
                "target_domain": data.get("target_domain", "general"),
                "raw_jd": jd_text[:2000],
            }
        except Exception as exc:
            logger.warning("[MATCHER AGENT] OpenAI JD parse failed, using heuristic: %s", exc)
            return self._parse_jd_heuristic(jd_text)

    def match(self, candidate: ExtractorResult, jd_parsed: dict[str, Any]) -> MatcherResult:
        logger.info("[MATCHER AGENT] Matching candidate: %s", candidate.name or "Unknown")
        cand_skills = set(candidate.skills)
        required = set(jd_parsed.get("required_skills", []))
        preferred = set(jd_parsed.get("preferred_skills", []))

        matched_required = sorted(cand_skills & required)
        matched_preferred = sorted(cand_skills & preferred)
        missing_required = sorted(required - cand_skills)
        missing_preferred = sorted(preferred - cand_skills)

        # Recall: fraction of required JD skills matched; Precision: fraction of candidate skills relevant to required JD skills
        recall = len(matched_required) / len(required) if required else 1.0
        precision = len(matched_required) / len(cand_skills) if cand_skills else 0.0
        f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0

        min_exp = float(jd_parsed.get("min_experience", 0.0))
        experience_match = candidate.experience_years >= min_exp

        irrelevant_experience = False
        irrelevant_reason = ""
        target_domain = jd_parsed.get("target_domain", "general")
        if target_domain != "general":
            domain_skills = self.DOMAIN_SKILLS.get(target_domain, set())
            cand_domain_skills = cand_skills & domain_skills
            if not cand_domain_skills and candidate.experience_years > 0:
                irrelevant_experience = True
                irrelevant_reason = (
                    f"Candidate background does not align with {target_domain} domain "
                    f"(no relevant skills found despite {candidate.experience_years} years experience)"
                )

        skill_score = min((len(matched_required) * 10) + (len(matched_preferred) * 3), 70.0)
        exp_score = min(candidate.experience_years * 3.0, 20.0)
        if not experience_match:
            exp_score *= 0.5
        domain_bonus = 10.0 if not irrelevant_experience else 0.0

        raw_total = skill_score + exp_score + domain_bonus
        total = round(min(raw_total, 100.0), 1)

        breakdown = {
            "required_skills_match": round(len(matched_required) * 10.0, 1),
            "preferred_skills_match": round(len(matched_preferred) * 3.0, 1),
            "skill_score_capped": round(skill_score, 1),
            "experience_score": round(exp_score, 1),
            "domain_alignment_bonus": domain_bonus,
            "total": total,
        }

        return MatcherResult(
            candidate_name=candidate.name or "Unknown",
            matched_required=matched_required,
            matched_preferred=matched_preferred,
            missing_required=missing_required,
            missing_preferred=missing_preferred,
            precision=round(precision, 3),
            recall=round(recall, 3),
            f1_score=round(f1, 3),
            experience_match=experience_match,
            irrelevant_experience=irrelevant_experience,
            irrelevant_reason=irrelevant_reason,
            total_score=total,
            scoring_breakdown=breakdown,
        )


class RankingAgent:
    def __init__(self):
        self.last_jd_hash: str | None = None
        logger.info("[RANKING AGENT] Initialized")

    def rank(
        self,
        candidates: list[ExtractorResult],
        match_results: list[MatcherResult],
        top_k: int | None = None,
        cutoff_score: float = 60.0,
    ) -> list[RankedCandidate]:
        logger.info("[RANKING AGENT] Ranking %d candidates", len(candidates))

        combined: list[dict[str, Any]] = []
        for cand, match in zip(candidates, match_results):
            adjusted_score = match.total_score
            if match.irrelevant_experience:
                adjusted_score = round(adjusted_score * 0.5, 1)

            combined.append({
                "candidate": cand,
                "match": match,
                "adjusted_score": adjusted_score,
                "matched_required_count": len(match.matched_required),
                "experience_years": cand.experience_years,
            })

        combined.sort(
            key=lambda x: (
                -x["adjusted_score"],
                -x["matched_required_count"],
                -x["experience_years"],
                (x["candidate"].name or "").lower(),
            )
        )

        ranked: list[RankedCandidate] = []
        for idx, item in enumerate(combined):
            rank = idx + 1
            score = item["adjusted_score"]
            if top_k is not None:
                selected = rank <= top_k
                reason = f"Top {top_k} candidate" if selected else f"Rank {rank} exceeds top_k={top_k}"
            else:
                selected = score >= cutoff_score
                reason = (
                    f"Score {score} >= cutoff {cutoff_score}"
                    if selected
                    else f"Score {score} < cutoff {cutoff_score}"
                )

            ranked.append(
                RankedCandidate(
                    rank=rank,
                    candidate_name=item["candidate"].name or "Unknown",
                    email=item["candidate"].email,
                    total_score=score,
                    matched_required_count=item["matched_required_count"],
                    experience_years=item["experience_years"],
                    selected=selected,
                    selection_reason=reason,
                )
            )

        logger.info("[RANKING AGENT] Ranking complete. Selected: %d", sum(1 for r in ranked if r.selected))
        return ranked

    def rerank_on_jd_change(self, jd_text: str) -> bool:
        jd_hash = hashlib.md5(jd_text.encode("utf-8")).hexdigest()
        changed = self.last_jd_hash is not None and jd_hash != self.last_jd_hash
        self.last_jd_hash = jd_hash
        return changed


class ReportAgent:
    def __init__(self, output_dir: Path = OUTPUT_DIR):
        self.output_dir = output_dir
        self.output_dir.mkdir(exist_ok=True)

    def generate(
        self,
        ranked_candidates: list[RankedCandidate],
        match_results: list[MatcherResult],
        prefix: str = "evaluation_report",
    ) -> tuple[Path, Path]:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = self.output_dir / f"{prefix}_{timestamp}.json"
        md_path = self.output_dir / f"{prefix}_{timestamp}.md"

        payload = {
            "generated_at": datetime.now().isoformat(),
            "ranked_candidates": [r.to_dict() for r in ranked_candidates],
            "match_details": [m.to_dict() for m in match_results],
        }
        json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

        lines = [
            "# Candidate Screening Report",
            "",
            "| Rank | Candidate | Score | Req Matched | Exp (yrs) | Selected | Reason |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for r in ranked_candidates:
            lines.append(
                f"| {r.rank} | {r.candidate_name} | {r.total_score} | "
                f"{r.matched_required_count} | {r.experience_years} | "
                f"{'Yes' if r.selected else 'No'} | {r.selection_reason} |"
            )
        md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        return json_path, md_path