"""Resume text extraction parsers for multi-agent screening system."""

from __future__ import annotations

import re
from io import BytesIO
from pathlib import Path
from typing import Final

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - optional dependency
    PdfReader = None  # type: ignore[assignment,misc]

try:
    from docx import Document
except ImportError:  # pragma: no cover - optional dependency
    Document = None  # type: ignore[assignment,misc]


_WS_RE: Final = re.compile(r"[ \t]+")
_BLANK_LINES_RE: Final = re.compile(r"\n{3,}")


def _normalize_whitespace(text: str) -> str:
    """Collapse horizontal whitespace and excess blank lines while preserving line breaks."""
    if not text:
        return ""
    lines = [_WS_RE.sub(" ", line).strip() for line in text.splitlines()]
    joined = "\n".join(lines).strip()
    return _BLANK_LINES_RE.sub("\n\n", joined)


def _extract_pdf(file_bytes: bytes) -> str:
    if PdfReader is None:
        raise RuntimeError("pypdf is not installed")
    reader = PdfReader(BytesIO(file_bytes))
    if not reader.pages:
        return ""
    parts: list[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if text.strip():
            parts.append(text)
    return _normalize_whitespace("\n".join(parts))


def _extract_docx(file_bytes: bytes) -> str:
    if Document is None:
        raise RuntimeError("python-docx is not installed")
    doc = Document(BytesIO(file_bytes))
    parts: list[str] = []

    # 1. Headers (often hold candidate name, email, phone)
    seen_headers: set[str] = set()
    for section in doc.sections:
        for p in section.header.paragraphs:
            line = p.text.strip()
            if line and line not in seen_headers:
                seen_headers.add(line)
                parts.append(line)

    # 2. Body paragraphs
    for p in doc.paragraphs:
        if p.text.strip():
            parts.append(p.text)

    # 3. Tables (common in multi-column resumes and skill grids)
    for table in doc.tables:
        for row in table.rows:
            row_cells: list[str] = []
            seen_cells: set[int] = set()
            for cell in row.cells:
                # Avoid duplicate text from merged cells
                cell_id = id(cell._tc)
                if cell_id in seen_cells:
                    continue
                seen_cells.add(cell_id)
                cell_text = " ".join(p.text.strip() for p in cell.paragraphs if p.text.strip())
                if cell_text:
                    row_cells.append(cell_text)
            if row_cells:
                parts.append(" | ".join(row_cells))

    return _normalize_whitespace("\n".join(parts))


def _extract_text(file_bytes: bytes) -> str:
    """Decode bytes as UTF-8 with fallback encodings."""
    for encoding in ("utf-8-sig", "utf-8", "utf-16", "cp1252", "latin-1"):
        try:
            return _normalize_whitespace(file_bytes.decode(encoding))
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode text file")


def extract_text_from_file(filename: str, file_bytes: bytes) -> str:
    """
    Extract and normalize text from a resume file.

    Supports: .pdf, .docx, .txt, .md
    Raises ValueError or RuntimeError on unsupported types or extraction failures.
    """
    if not file_bytes:
        return ""

    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf(file_bytes)
    if suffix == ".docx":
        return _extract_docx(file_bytes)
    if suffix in {".txt", ".md"}:
        return _extract_text(file_bytes)

    raise ValueError(f"Unsupported file type: {suffix or filename}")