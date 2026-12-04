"""Deterministic citation validator against stored statutory corpus sections."""

from __future__ import annotations

import re
from difflib import SequenceMatcher
from typing import List, Optional

from ..retrieval.retriever import StatutoryRetriever, StatutorySection, retriever as default_retriever
from ..schemas import CitationCheckResult, CitationVerifyItem, CitationVerifyResponse


def _normalize_for_match(text: str) -> str:
    # Normalize curly quotes and whitespace while preserving all words and punctuation order
    cleaned = (
        text.replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .strip()
        .strip('"')
        .strip("'")
    )
    return re.sub(r"\s+", " ", cleaned.lower()).strip()


class CitationValidator:
    """Strictly validates quoted statutory text against stored corpus sections."""

    def __init__(self, corpus_retriever: StatutoryRetriever = default_retriever) -> None:
        self.retriever = corpus_retriever

    def verify_quote(
        self,
        claim_id: str,
        quoted_text: str,
        section_id: Optional[str] = None,
        doc_id: Optional[str] = None,
        section_number: Optional[str] = None,
    ) -> CitationCheckResult:
        status = self.retriever.get_corpus_status()
        target_id = section_id or doc_id

        if not status.verification_available:
            return CitationCheckResult(
                claim_id=claim_id,
                doc_id=doc_id,
                section_id=section_id,
                quoted_text=quoted_text,
                verified=False,
                match_score=0.0,
                status="corpus_unavailable",
                reason="Insufficient statutory evidence: no authentic statutory documents are loaded. Legal verification is disabled.",
            )

        norm_quote = _normalize_for_match(quoted_text)
        if not norm_quote:
            return CitationCheckResult(
                claim_id=claim_id,
                doc_id=doc_id,
                section_id=section_id,
                quoted_text=quoted_text,
                verified=False,
                match_score=0.0,
                status="rejected",
                reason="Rejected: empty quotation provided.",
            )

        sections_by_id = {sec.section_id: sec for sec in self.retriever.sections}

        # If a specific section identifier was cited, verify it exists first; never guess.
        if target_id:
            if target_id not in sections_by_id:
                return CitationCheckResult(
                    claim_id=claim_id,
                    doc_id=doc_id,
                    section_id=section_id,
                    quoted_text=quoted_text,
                    verified=False,
                    match_score=0.0,
                    status="rejected",
                    reason=f"Rejected: referenced statutory section '{target_id}' does not exist in stored corpus.",
                )
            candidates: List[StatutorySection] = [sections_by_id[target_id]]
        elif section_number:
            target_sec_norm = _normalize_for_match(section_number)
            candidates = [
                sec
                for sec in self.retriever.sections
                if _normalize_for_match(sec.section_number) == target_sec_norm
            ]
            if not candidates:
                return CitationCheckResult(
                    claim_id=claim_id,
                    doc_id=doc_id,
                    section_id=section_id,
                    section_number=section_number,
                    quoted_text=quoted_text,
                    verified=False,
                    match_score=0.0,
                    status="rejected",
                    reason=f"Rejected: section number '{section_number}' was not found in stored corpus.",
                )
        else:
            candidates = list(self.retriever.sections)

        best_section: Optional[StatutorySection] = None
        best_ratio = 0.0
        exact_substring_matched = False

        for sec in candidates:
            norm_source = _normalize_for_match(sec.exact_text)
            if norm_quote == norm_source or (len(norm_quote) >= 12 and norm_quote in norm_source):
                best_section = sec
                best_ratio = 1.0
                exact_substring_matched = True
                break

            ratio = SequenceMatcher(None, norm_quote, norm_source).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_section = sec

        pct = round(best_ratio * 100.0, 2)

        if exact_substring_matched and best_section is not None:
            return CitationCheckResult(
                claim_id=claim_id,
                doc_id=best_section.document_id,
                section_id=best_section.section_id,
                document_name=best_section.document_name,
                section_number=best_section.section_number,
                page_number=best_section.page_number,
                source_citation=best_section.source_citation,
                sha256=best_section.sha256,
                quoted_text=quoted_text,
                source_text=best_section.exact_text,
                verified=True,
                match_score=pct,
                status="verified",
                reason="Verified: quotation matches stored statutory source text verbatim.",
            )

        # Strict rejection for modified, fabricated, or unsupported quotations
        if best_section is not None and target_id:
            return CitationCheckResult(
                claim_id=claim_id,
                doc_id=best_section.document_id,
                section_id=best_section.section_id,
                document_name=best_section.document_name,
                section_number=best_section.section_number,
                page_number=best_section.page_number,
                source_citation=best_section.source_citation,
                sha256=best_section.sha256,
                quoted_text=quoted_text,
                source_text=best_section.exact_text,
                verified=False,
                match_score=pct,
                status="rejected",
                reason="Rejected: quotation does not match the stored wording of the cited statutory section.",
            )

        return CitationCheckResult(
            claim_id=claim_id,
            doc_id=doc_id,
            section_id=section_id,
            quoted_text=quoted_text,
            verified=False,
            match_score=pct,
            status="rejected",
            reason="Rejected: unsupported citation — quotation does not match any stored statutory section.",
        )

    def verify_batch(self, claims: List[CitationVerifyItem]) -> CitationVerifyResponse:
        status = self.retriever.get_corpus_status()
        results = [
            self.verify_quote(
                claim_id=item.claim_id,
                quoted_text=item.quoted_text,
                section_id=item.section_id,
                doc_id=item.doc_id,
                section_number=item.section_number,
            )
            for item in claims
        ]

        verified_count = sum(1 for r in results if r.status == "verified")
        insufficient_count = sum(
            1 for r in results if r.status in {"insufficient_evidence", "corpus_unavailable"}
        )
        rejected_count = sum(1 for r in results if r.status == "rejected")

        if not status.verification_available:
            return CitationVerifyResponse(
                corpus_available=False,
                verification_enabled=False,
                message="Insufficient statutory evidence: legal verification is disabled until authentic statutory documents are loaded.",
                verified_count=0,
                insufficient_count=insufficient_count,
                rejected_count=rejected_count,
                results=results,
            )

        return CitationVerifyResponse(
            corpus_available=True,
            verification_enabled=True,
            message="Citation verification completed against stored statutory corpus.",
            verified_count=verified_count,
            insufficient_count=insufficient_count,
            rejected_count=rejected_count,
            results=results,
        )


citation_validator = CitationValidator()
