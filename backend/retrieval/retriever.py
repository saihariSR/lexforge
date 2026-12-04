"""BM25 statutory document loader, corpus status checker, and retriever."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..config import settings
from ..schemas import CorpusDocumentSummary, CorpusStatus, StatutorySectionRecord
from ..storage import (
    init_db,
    list_corpus_documents,
    list_corpus_sections,
    upsert_corpus_document,
)
from .ingestion import (
    IGNORED_FILENAMES,
    SUPPORTED_EXTENSIONS,
    IngestionError,
    ingest_bytes,
    ingest_file,
)

try:
    from rank_bm25 import BM25Okapi
except ImportError:  # pragma: no cover
    BM25Okapi = None


@dataclass
class StatutorySection:
    section_id: str
    document_id: str
    document_name: str
    framework_id: str
    jurisdiction_id: str
    section_number: str
    section_title: str
    exact_text: str
    page_number: Optional[int]
    source_citation: str
    sha256: str


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class StatutoryRetriever:
    """Manages authentic statutory documents in SQLite + BM25 index."""

    def __init__(
        self,
        corpus_dir: Path | None = None,
        db_path: Path | None = None,
    ) -> None:
        self.corpus_dir = corpus_dir or settings.corpus_dir
        self.db_path = db_path
        self.sections: List[StatutorySection] = []
        self.documents: List[Dict[str, Any]] = []
        self._bm25: Optional[Any] = None
        self._last_error: Optional[str] = None

    def _effective_db_path(self) -> Path:
        return self.db_path or settings.db_path

    def load(self) -> CorpusStatus:
        """Sync any files on disk in corpus_dir into SQLite, then rebuild BM25 index."""
        self.sections = []
        self.documents = []
        self._bm25 = None
        self._last_error = None

        try:
            db_target = self._effective_db_path()
            init_db(db_target)
            self.corpus_dir.mkdir(parents=True, exist_ok=True)

            existing_hashes = {
                doc["sha256"] for doc in list_corpus_documents(db_target)
            }

            files = sorted(
                path
                for path in self.corpus_dir.iterdir()
                if path.is_file()
                and not path.name.startswith(".")
                and path.name not in IGNORED_FILENAMES
                and path.suffix.lower() in SUPPORTED_EXTENSIONS
            )

            for file_path in files:
                raw_bytes = file_path.read_bytes()
                import hashlib

                file_sha = hashlib.sha256(raw_bytes).hexdigest()
                if file_sha in existing_hashes:
                    continue
                doc_record, sec_records = ingest_file(file_path)
                upsert_corpus_document(doc_record, sec_records, db_target)
                existing_hashes.add(file_sha)

            self._reload_from_db()
            return self.get_corpus_status()
        except Exception as exc:  # noqa: BLE001
            self._last_error = str(exc)
            return CorpusStatus(
                status="error",
                corpus_dir=str(self.corpus_dir),
                documents_count=0,
                chunks_count=0,
                verification_available=False,
                message=f"Failed to load statutory corpus: {exc}",
            )

    def _reload_from_db(self) -> None:
        db_target = self._effective_db_path()
        self.documents = list_corpus_documents(db_target)
        raw_sections = list_corpus_sections(db_target)
        self.sections = [
            StatutorySection(
                section_id=row["section_id"],
                document_id=row["document_id"],
                document_name=row["document_name"],
                framework_id=row["framework_id"],
                jurisdiction_id=row["jurisdiction_id"],
                section_number=row["section_number"],
                section_title=row.get("section_title") or "",
                exact_text=row["exact_text"],
                page_number=row.get("page_number"),
                source_citation=row["source_citation"],
                sha256=row["sha256"],
            )
            for row in raw_sections
        ]

        if self.sections and BM25Okapi is not None:
            tokenized = [
                _tokenize(f"{s.section_number} {s.section_title} {s.exact_text}")
                for s in self.sections
            ]
            self._bm25 = BM25Okapi(tokenized)
        else:
            self._bm25 = None

    def ingest_upload(
        self,
        *,
        filename: str,
        raw_bytes: bytes,
        framework_id: str = "unspecified",
        jurisdiction_id: str = "unspecified",
        source_citation: Optional[str] = None,
    ) -> Tuple[CorpusDocumentSummary, List[StatutorySectionRecord], CorpusStatus]:
        """Ingest uploaded PDF/TXT/MD/JSON document, persist source + sections, and reindex."""
        db_target = self._effective_db_path()
        init_db(db_target)
        self.corpus_dir.mkdir(parents=True, exist_ok=True)

        safe_name = Path(filename).name
        target_path = self.corpus_dir / safe_name

        doc_record, sec_records = ingest_bytes(
            filename=safe_name,
            raw_bytes=raw_bytes,
            framework_id=framework_id,
            jurisdiction_id=jurisdiction_id,
            source_citation=source_citation,
            file_path=str(target_path),
        )

        # Save source bytes under a stable collision-safe name if another file already uses safe_name
        if target_path.exists():
            import hashlib

            existing_sha = hashlib.sha256(target_path.read_bytes()).hexdigest()
            if existing_sha != doc_record["sha256"]:
                target_path = self.corpus_dir / f"{target_path.stem}_{doc_record['sha256'][:8]}{target_path.suffix}"
                doc_record["file_path"] = str(target_path)

        target_path.write_bytes(raw_bytes)
        upsert_corpus_document(doc_record, sec_records, db_target)
        self._reload_from_db()

        return (
            CorpusDocumentSummary(**doc_record),
            [StatutorySectionRecord(**sec) for sec in sec_records],
            self.get_corpus_status(),
        )

    def ingest_text_payload(
        self,
        *,
        document_name: str,
        content: str,
        framework_id: str = "unspecified",
        jurisdiction_id: str = "unspecified",
        source_citation: Optional[str] = None,
    ) -> Tuple[CorpusDocumentSummary, List[StatutorySectionRecord], CorpusStatus]:
        safe_name = Path(document_name).name
        if not Path(safe_name).suffix:
            safe_name = f"{safe_name}.txt"
        elif Path(safe_name).suffix.lower() not in {".txt", ".md"}:
            raise IngestionError("Text ingestion requires a .txt or .md document_name (or omit extension).")
        return self.ingest_upload(
            filename=safe_name,
            raw_bytes=content.encode("utf-8"),
            framework_id=framework_id,
            jurisdiction_id=jurisdiction_id,
            source_citation=source_citation,
        )

    def get_corpus_status(self) -> CorpusStatus:
        if self._last_error:
            return CorpusStatus(
                status="error",
                corpus_dir=str(self.corpus_dir),
                documents_count=0,
                chunks_count=0,
                verification_available=False,
                message=self._last_error,
            )

        if not self.documents or not self.sections:
            return CorpusStatus(
                status="empty",
                corpus_dir=str(self.corpus_dir),
                documents_count=0,
                chunks_count=0,
                verification_available=False,
                message=(
                    "Insufficient statutory evidence: no authentic statutory documents are loaded. "
                    "Legal verification is disabled until statutory documents are ingested."
                ),
            )

        return CorpusStatus(
            status="ready",
            corpus_dir=str(self.corpus_dir),
            documents_count=len(self.documents),
            chunks_count=len(self.sections),
            verification_available=True,
            message="Authentic statutory corpus loaded and indexed for BM25 retrieval.",
        )

    def get_document_summaries(self) -> List[CorpusDocumentSummary]:
        return [
            CorpusDocumentSummary(
                document_id=doc["document_id"],
                document_name=doc["document_name"],
                framework_id=doc["framework_id"],
                jurisdiction_id=doc["jurisdiction_id"],
                source_citation=doc["source_citation"],
                file_type=doc["file_type"],
                sha256=doc["sha256"],
                page_count=doc.get("page_count"),
                sections_count=doc.get("sections_count", 0),
                ingested_at=doc["ingested_at"],
            )
            for doc in self.documents
        ]


    def search(
        self,
        query: str,
        top_k: int = 5,
        jurisdictions: Optional[List[str]] = None,
        frameworks: Optional[List[str]] = None,
        document_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Retrieve relevant statutory sections with balanced BM25 ranking."""
        if not self.sections or top_k <= 0:
            return []

        candidates = list(self.sections)

        if document_id:
            candidates = [s for s in candidates if s.document_id == document_id]

        if jurisdictions:
            jur_set = {j.strip().lower() for j in jurisdictions if j.strip()}
            candidates = [
                s for s in candidates
                if s.jurisdiction_id.lower() in jur_set
            ]

        if frameworks:
            fw_set = {f.strip().lower() for f in frameworks if f.strip()}
            candidates = [
                s for s in candidates
                if s.framework_id.lower() in fw_set
            ]

        if not candidates:
            return []

        query_tokens = _tokenize(query)
        if not query_tokens:
            return []

        # Remove generic words that add little legal-search value.
        stopwords = {
            "what", "when", "where", "which", "who", "why", "how",
            "the", "a", "an", "and", "or", "but", "to", "of", "in",
            "on", "for", "by", "with", "from", "as", "at", "is",
            "are", "was", "were", "be", "being", "been", "that",
            "this", "these", "those", "it", "its", "their", "they",
            "them", "using", "use", "used", "apply", "applies",
            "applicable", "organizations",
        }

        meaningful_tokens = [
            token for token in query_tokens if token not in stopwords
        ]

        if not meaningful_tokens:
            meaningful_tokens = query_tokens

        # Expand common legal terminology variants.
        expanded_tokens = list(meaningful_tokens)

        if "personal" in meaningful_tokens:
            if "data" in meaningful_tokens:
                expanded_tokens.append("information")
            if "information" in meaningful_tokens:
                expanded_tokens.append("data")

        if (
            "artificial" in meaningful_tokens
            or "intelligence" in meaningful_tokens
        ):
            expanded_tokens.append("ai")

        search_tokens = list(dict.fromkeys(expanded_tokens))
        query_set = set(search_tokens)

        # Give greater weight to the central legal concepts.
        weights = {
            "personal": 2.0,
            "data": 2.0,
            "information": 2.0,
            "privacy": 1.8,
            "processing": 1.6,
            "process": 1.2,
            "artificial": 1.5,
            "intelligence": 1.5,
            "ai": 1.5,
            "system": 1.2,
            "systems": 1.2,
            "obligation": 1.0,
            "obligations": 1.0,
            "requirement": 0.8,
            "requirements": 0.8,
            "shall": 0.5,
            "must": 0.5,
        }

        total_weight = sum(weights.get(t, 1.0) for t in query_set)

        tokenized_sections = [
            _tokenize(
                f"{s.section_number} {s.section_title} {s.exact_text}"
            )
            for s in candidates
        ]

        if BM25Okapi is not None:
            bm25 = BM25Okapi(tokenized_sections)
            raw_scores = [
                float(score)
                for score in bm25.get_scores(search_tokens)
            ]
        else:
            raw_scores = [0.0] * len(candidates)

        max_bm25 = max([max(score, 0.0) for score in raw_scores] or [0.0])

        scored_items = []

        for sec, tokens, bm25_raw in zip(
            candidates, tokenized_sections, raw_scores
        ):
            token_set = set(tokens)

            matched_weight = sum(
                weights.get(token, 1.0)
                for token in query_set
                if token in token_set
            )

            if matched_weight == 0 and bm25_raw <= 0:
                continue

            coverage = matched_weight / max(total_weight, 1.0)

            bm25_normalized = (
                max(bm25_raw, 0.0) / max_bm25
                if max_bm25 > 0
                else 0.0
            )

            text_lower = sec.exact_text.lower()

            # Boost exact legal concepts and phrases.
            phrase_bonus = 0.0

            phrases = [
                ("personal data", 0.10),
                ("personal information", 0.10),
                ("processing of personal data", 0.12),
                ("processing of personal information", 0.12),
                ("artificial intelligence", 0.10),
                ("high-risk ai system", 0.08),
                ("data protection", 0.08),
            ]

            for phrase, bonus in phrases:
                if phrase in text_lower:
                    phrase_bonus += bonus

            # Avoid letting amendment cross-references dominate
            # searches that are not specifically about amendments.
            amendment_penalty = 1.0
            if (
                "amendment to " in text_lower
                and "amendment" not in query.lower()
            ):
                amendment_penalty = 0.65

            combined_score = (
                0.35 * bm25_normalized
                + 0.65 * coverage
                + min(phrase_bonus, 0.30)
            ) * amendment_penalty

            if combined_score > 0:
                scored_items.append((sec, combined_score))

        scored_items.sort(
            key=lambda item: item[1],
            reverse=True,
        )

        # When multiple frameworks are explicitly requested,
        # interleave their ranked results to improve coverage.
        if frameworks and len(frameworks) > 1:
            grouped = {}

            for sec, score in scored_items:
                grouped.setdefault(sec.framework_id, []).append((sec, score))

            balanced_items = []
            framework_order = [
                framework
                for framework in frameworks
                if framework in grouped
            ]

            # Preserve the requested framework order.
            for index in range(top_k):
                for framework in framework_order:
                    if index < len(grouped[framework]):
                        balanced_items.append(grouped[framework][index])

            scored_items = balanced_items

        return [
            {
                "section_id": sec.section_id,
                "document_id": sec.document_id,
                "document_name": sec.document_name,
                "framework_id": sec.framework_id,
                "jurisdiction_id": sec.jurisdiction_id,
                "section_number": sec.section_number,
                "section_title": sec.section_title,
                "exact_quotation": sec.exact_text,
                "page_number": sec.page_number,
                "source_citation": sec.source_citation,
                "sha256": sec.sha256,
                "score": round(float(score), 4),
            }
            for sec, score in scored_items[:top_k]
        ]


retriever = StatutoryRetriever()
