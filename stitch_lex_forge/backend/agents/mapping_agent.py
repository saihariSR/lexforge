"""Agent 2: Statutory Mapping Agent backed strictly by BM25 corpus retrieval."""

from __future__ import annotations

from typing import Dict, List, Tuple

from pydantic import BaseModel, Field

from ..llm.gemini_client import gemini_client
from ..retrieval.retriever import StatutoryRetriever, retriever as default_retriever
from ..schemas import IntakeProfile, MappedObligation, MappingResult


class _LLMMappingEntry(BaseModel):
    section_id: str
    obligation_type: str
    applicability_explanation: str


class _LLMMappingList(BaseModel):
    entries: List[_LLMMappingEntry] = Field(default_factory=list)


def _classify_obligation(text: str) -> str:
    lower = text.lower()
    if any(w in lower for w in ["prohibited", "prohibit", "forbidden", "shall not"]):
        return "prohibition"
    if any(w in lower for w in ["erasure", "erase", "opt out", "opt-out", "human", "oversight", "consent", "right to"]):
        return "mandatory_right"
    if any(w in lower for w in ["assessment", "localization", "unless", "condition", "prior"]):
        return "conditional"
    return "governance"


class MappingAgent:
    """Retrieves relevant statutory sections via BM25 and maps them without inventing citations."""

    name = "mapping_agent"

    def __init__(self, corpus_retriever: StatutoryRetriever = default_retriever) -> None:
        self.retriever = corpus_retriever

    def run(self, intake: IntakeProfile) -> Tuple[MappingResult, str, str]:
        corpus_status = self.retriever.get_corpus_status()
        if not corpus_status.verification_available:
            return (
                MappingResult(
                    corpus_available=False,
                    evidence_sufficient=False,
                    message=(
                        "Insufficient statutory evidence: no authentic statutory documents are loaded "
                        "in the corpus. Regulatory mapping cannot verify statutory citations."
                    ),
                    mappings=[],
                ),
                "not_invoked",
                "Skipped Gemini mapping because statutory corpus is empty.",
            )

        # Search using jurisdiction/framework filters first; if strict filters return 0 hits,
        # also check unfiltered BM25 only when jurisdictions/frameworks are broad, OR report insufficient evidence.
        hits_by_id: Dict[str, Dict] = {}
        for query in intake.search_queries or [intake.feature_description]:
            # First search matching target jurisdictions/frameworks
            filtered_hits = self.retriever.search(
                query=query,
                top_k=8,
                jurisdictions=intake.target_jurisdictions,
                frameworks=intake.target_frameworks,
            )
            for hit in filtered_hits:
                sid = hit["section_id"]
                if sid not in hits_by_id or hit["score"] > hits_by_id[sid]["score"]:
                    hits_by_id[sid] = hit

            # Also search by jurisdiction alone or framework alone so cross-framework overlaps aren't missed
            jur_hits = self.retriever.search(
                query=query,
                top_k=6,
                jurisdictions=intake.target_jurisdictions,
            )
            for hit in jur_hits:
                sid = hit["section_id"]
                if sid not in hits_by_id or hit["score"] > hits_by_id[sid]["score"]:
                    hits_by_id[sid] = hit

            fw_hits = self.retriever.search(
                query=query,
                top_k=6,
                frameworks=intake.target_frameworks,
            )
            for hit in fw_hits:
                sid = hit["section_id"]
                if sid not in hits_by_id or hit["score"] > hits_by_id[sid]["score"]:
                    hits_by_id[sid] = hit

        # If target metadata filters didn't match stored metadata tags (e.g., generic ingested docs),
        # fall back to lexical BM25 across all loaded authentic sections.
        if not hits_by_id:
            for query in intake.search_queries or [intake.feature_description]:
                broad_hits = self.retriever.search(query=query, top_k=8)
                for hit in broad_hits:
                    sid = hit["section_id"]
                    if sid not in hits_by_id or hit["score"] > hits_by_id[sid]["score"]:
                        hits_by_id[sid] = hit

        ranked_hits = sorted(hits_by_id.values(), key=lambda h: h["score"], reverse=True)[:10]
        if not ranked_hits:
            return (
                MappingResult(
                    corpus_available=True,
                    evidence_sufficient=False,
                    message=(
                        "Insufficient statutory evidence: no statutory sections in the loaded corpus "
                        "matched the product feature's terms."
                    ),
                    mappings=[],
                ),
                "not_invoked",
                "No retrieved statutory sections matched the query.",
            )

        # Optional Gemini applicability summary strictly constrained to retrieved section_ids
        explanations_by_id: Dict[str, Tuple[str, str]] = {}
        llm_mode = "deterministic_fallback"
        llm_note = "Mapped retrieved statutory sections deterministically."

        context_lines = "\n".join(
            f"- section_id={h['section_id']} | {h['document_name']} {h['section_number']}: {h['exact_quotation']}"
            for h in ranked_hits
        )
        prompt = (
            "You are a compliance-engineering mapper. Map ONLY the provided statutory sections below "
            "to the product feature. NEVER invent new section_id values or modify quotations.\n"
            f"Feature: {intake.feature_name}\n"
            f"Data Types: {', '.join(intake.data_types)}\n"
            f"Activities: {', '.join(intake.processing_activities)}\n"
            f"Retrieved Sections:\n{context_lines}\n"
            "Return JSON with entries containing section_id, obligation_type (prohibition|conditional|mandatory_right|governance), "
            "and a concise applicability_explanation."
        )
        llm_out, llm_mode, llm_note = gemini_client.try_generate_structured(prompt, _LLMMappingList)
        valid_ids = {h["section_id"] for h in ranked_hits}
        if llm_out is not None:
            for entry in llm_out.entries:
                if entry.section_id in valid_ids:
                    ob_type = entry.obligation_type
                    if ob_type not in {"prohibition", "conditional", "mandatory_right", "governance"}:
                        ob_type = "governance"
                    explanations_by_id[entry.section_id] = (ob_type, entry.applicability_explanation.strip())

        mappings: List[MappedObligation] = []
        for idx, hit in enumerate(ranked_hits, start=1):
            sid = hit["section_id"]
            if sid in explanations_by_id:
                ob_type, explanation = explanations_by_id[sid]
            else:
                ob_type = _classify_obligation(hit["exact_quotation"])
                explanation = (
                    f"Retrieved {hit['section_number']} from {hit['document_name']} "
                    f"({hit['jurisdiction_id']}) based on relevance to {', '.join(intake.data_types)} "
                    f"and {', '.join(intake.processing_activities)}."
                )

            mappings.append(
                MappedObligation(
                    mapping_id=f"MAP-{idx:02d}",
                    section_id=sid,
                    document_id=hit["document_id"],
                    document_name=hit["document_name"],
                    framework_id=hit["framework_id"],
                    jurisdiction_id=hit["jurisdiction_id"],
                    section_number=hit["section_number"],
                    page_number=hit.get("page_number"),
                    source_citation=hit["source_citation"],
                    sha256=hit["sha256"],
                    exact_quotation=hit["exact_quotation"],
                    obligation_type=ob_type,  # type: ignore[arg-type]
                    applicability_explanation=explanation,
                    relevant_data_types=list(intake.data_types),
                    retrieval_score=hit["score"],
                )
            )

        return (
            MappingResult(
                corpus_available=True,
                evidence_sufficient=True,
                message=f"Mapped {len(mappings)} retrieved statutory section(s) from the loaded corpus.",
                mappings=mappings,
            ),
            llm_mode,
            llm_note,
        )
