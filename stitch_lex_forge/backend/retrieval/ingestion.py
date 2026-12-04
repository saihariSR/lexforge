"""Statutory document ingestion pipeline for PDF, text, markdown, and JSON files.

Preserves exact original statutory wording, section numbers, page numbers (when available),
and document metadata without rewriting or fabricating legal content.
"""

from __future__ import annotations

import hashlib
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".json"}
IGNORED_FILENAMES = {"README.md"}

# Matches authentic statutory section headers while leaving body text untouched.
SECTION_HEADER_RE = re.compile(
    r"^\s*(?:#{1,4}\s*)?"
    r"("
    r"(?:Article|Art\.?)\s+[0-9]+(?:\([0-9a-zA-Z]+\))*(?:\.[0-9]+)*"
    r"|(?:Section|Sec\.?)\s+[0-9]+(?:\.[0-9]+)*(?:\([0-9a-zA-Z]+\))*"
    r"|§\s*[0-9]+(?:\.[0-9]+)*(?:\([0-9a-zA-Z]+\))*"
    r"|(?:Chapter|Title|Clause|Rule|Annex|Regulation)\s+[IVXLC0-9]+(?:\.[0-9]+)*"
    r")"
    r"(?:\s*[-–—:.]\s*(.*))?$",
    re.IGNORECASE,
)


class IngestionError(ValueError):
    """Raised when a document cannot be parsed or contains no extractable statutory text."""


def _slugify(value: str, fallback: str = "item") -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug[:48] or fallback


def build_stable_document_id(document_name: str, sha256_hex: str) -> str:
    stem = Path(document_name).stem or document_name
    return f"doc-{_slugify(stem, 'statute')}-{sha256_hex[:12]}"


def build_stable_section_id(document_id: str, index: int, section_number: str) -> str:
    return f"{document_id}::sec-{index:04d}-{_slugify(section_number, 'section')}"


def extract_sections_from_text(
    raw_text: str,
    page_number: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Split raw statutory text into sections while preserving exact original wording."""
    normalized_lines = raw_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    sections: List[Dict[str, Any]] = []

    current_number: Optional[str] = None
    current_title: str = ""
    current_lines: List[str] = []

    def flush_current() -> None:
        nonlocal current_number, current_title, current_lines
        body = "\n".join(current_lines).strip()
        if not body:
            current_lines = []
            return
        sec_num = current_number or (
            f"Page {page_number}" if page_number is not None else f"Section {len(sections) + 1}"
        )
        sections.append(
            {
                "section_number": sec_num,
                "section_title": current_title.strip(),
                "exact_text": body,
                "page_number": page_number,
            }
        )
        current_lines = []

    for line in normalized_lines:
        match = SECTION_HEADER_RE.match(line)
        if match:
            flush_current()
            current_number = re.sub(r"\s+", " ", match.group(1).strip())
            current_title = (match.group(2) or "").strip()
            # Keep the exact header line inside the verbatim text block as well so
            # exact wording including heading/article number is preserved verbatim.
            current_lines = [line.strip()]
        else:
            current_lines.append(line)

    flush_current()

    # If no explicit statutory headers appeared and we had multiple blank-separated
    # paragraphs on a plain text document (no page number), split cleanly by blank lines
    # while keeping each paragraph's wording verbatim.
    if (
        page_number is None
        and len(sections) == 1
        and sections[0]["section_number"] == "Section 1"
        and not sections[0]["section_title"]
    ):
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", raw_text.strip()) if p.strip()]
        if len(paragraphs) > 1:
            return [
                {
                    "section_number": f"Paragraph {idx + 1}",
                    "section_title": "",
                    "exact_text": para,
                    "page_number": None,
                }
                for idx, para in enumerate(paragraphs)
            ]

    return sections


def _extract_pdf_pages(raw_bytes: bytes) -> Tuple[List[Dict[str, Any]], int]:
    if PdfReader is None:
        raise IngestionError(
            "PDF ingestion requires 'pypdf'. Install dependencies with pip install -r backend/requirements.txt."
        )
    try:
        reader = PdfReader(io.BytesIO(raw_bytes))
    except Exception as exc:  # noqa: BLE001
        raise IngestionError(f"Invalid or unreadable PDF file: {exc}") from exc

    page_count = len(reader.pages)
    if page_count == 0:
        raise IngestionError("PDF contains zero pages.")

    extracted: List[Dict[str, Any]] = []
    for idx, page in enumerate(reader.pages, start=1):
        page_text = (page.extract_text() or "").strip()
        if not page_text:
            continue
        page_sections = extract_sections_from_text(page_text, page_number=idx)
        extracted.extend(page_sections)

    if not extracted:
        raise IngestionError(
            "PDF contains no extractable text (it may be a scanned image-only PDF)."
        )
    return extracted, page_count


def _extract_json_sections(raw_text: str, default_citation: str) -> List[Dict[str, Any]]:
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise IngestionError(f"Invalid JSON statutory corpus file: {exc}") from exc

    items = data if isinstance(data, list) else data.get("clauses") or data.get("sections") or []
    if not isinstance(items, list):
        raise IngestionError("JSON corpus file must contain a list or a 'clauses'/'sections' array.")

    extracted: List[Dict[str, Any]] = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            continue
        exact_text = str(item.get("exact_text") or item.get("official_text") or item.get("text") or "").strip()
        if not exact_text:
            continue
        page_val = item.get("page_number")
        page_number = int(page_val) if isinstance(page_val, int) and page_val > 0 else None
        extracted.append(
            {
                "explicit_section_id": item.get("section_id") or item.get("doc_id"),
                "section_number": str(item.get("section_number") or item.get("article") or f"Section {idx + 1}"),
                "section_title": str(item.get("section_title") or item.get("title") or ""),
                "exact_text": exact_text,
                "page_number": page_number,
                "framework_id": item.get("framework_id"),
                "jurisdiction_id": item.get("jurisdiction_id"),
                "source_citation": str(item.get("source_citation") or default_citation),
            }
        )
    return extracted


def ingest_bytes(
    *,
    filename: str,
    raw_bytes: bytes,
    framework_id: str = "unspecified",
    jurisdiction_id: str = "unspecified",
    source_citation: Optional[str] = None,
    file_path: Optional[str] = None,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Parse PDF, TXT, MD, or JSON statutory bytes into document + section records."""
    safe_name = Path(filename).name
    ext = Path(safe_name).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise IngestionError(
            f"Unsupported file type '{ext}'. Supported formats: {', '.join(sorted(SUPPORTED_EXTENSIONS))}."
        )
    if not raw_bytes:
        raise IngestionError("Uploaded file is empty.")

    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()
    document_id = build_stable_document_id(safe_name, sha256_hex)
    citation = (source_citation or safe_name).strip()
    ingested_at = datetime.now(timezone.utc).isoformat()

    page_count: Optional[int] = None
    if ext == ".pdf":
        raw_sections, page_count = _extract_pdf_pages(raw_bytes)
    else:
        try:
            decoded = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            decoded = raw_bytes.decode("utf-8", errors="replace")

        if not decoded.strip():
            raise IngestionError("Document contains no readable text.")

        if ext == ".json":
            raw_sections = _extract_json_sections(decoded, citation)
        else:
            raw_sections = extract_sections_from_text(decoded, page_number=None)

    if not raw_sections:
        raise IngestionError("No statutory sections could be extracted from the document.")

    document_record: Dict[str, Any] = {
        "document_id": document_id,
        "document_name": safe_name,
        "framework_id": framework_id.strip() or "unspecified",
        "jurisdiction_id": jurisdiction_id.strip() or "unspecified",
        "source_citation": citation,
        "file_type": ext.lstrip("."),
        "file_path": file_path,
        "sha256": sha256_hex,
        "page_count": page_count,
        "sections_count": len(raw_sections),
        "ingested_at": ingested_at,
    }

    section_records: List[Dict[str, Any]] = []
    for idx, sec in enumerate(raw_sections, start=1):
        sec_num = sec["section_number"]
        explicit_id = sec.get("explicit_section_id")
        section_id = (
            str(explicit_id)
            if explicit_id
            else build_stable_section_id(document_id, idx, sec_num)
        )
        section_records.append(
            {
                "section_id": section_id,
                "document_id": document_id,
                "document_name": safe_name,
                "framework_id": str(sec.get("framework_id") or document_record["framework_id"]),
                "jurisdiction_id": str(sec.get("jurisdiction_id") or document_record["jurisdiction_id"]),
                "section_number": sec_num,
                "section_title": sec.get("section_title", ""),
                "exact_text": sec["exact_text"],
                "page_number": sec.get("page_number"),
                "source_citation": str(sec.get("source_citation") or citation),
                "sha256": sha256_hex,
            }
        )

    return document_record, section_records


def ingest_file(
    file_path: Path,
    framework_id: str = "unspecified",
    jurisdiction_id: str = "unspecified",
    source_citation: Optional[str] = None,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    if not file_path.exists() or not file_path.is_file():
        raise IngestionError(f"File not found: {file_path}")
    return ingest_bytes(
        filename=file_path.name,
        raw_bytes=file_path.read_bytes(),
        framework_id=framework_id,
        jurisdiction_id=jurisdiction_id,
        source_citation=source_citation,
        file_path=str(file_path),
    )
