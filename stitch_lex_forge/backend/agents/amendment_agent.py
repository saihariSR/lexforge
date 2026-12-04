"""Agent 6: Regulatory Amendment Impact Simulator Agent."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import List, Set, Tuple

from ..retrieval.retriever import StatutoryRetriever, retriever as default_retriever
from ..schemas import (
    AffectedRequirementDelta,
    AmendmentImpactReport,
    AmendmentSimulationRequest,
    AnalysisBundleResponse,
    ArchitectureResult,
    ConflictMatrixResult,
    EvidenceChainSummary,
    MappedObligation,
    MappingResult,
)
from ..validation.citation_validator import CitationValidator, citation_validator as default_validator
from .architecture_agent import ArchitectureAgent
from .conflict_agent import ConflictAgent


class AmendmentAgent:
    """Re-runs retrieval, conflict analysis, and architecture evaluation for a simulated amendment."""

    name = "amendment_agent"

    def __init__(
        self,
        corpus_retriever: StatutoryRetriever = default_retriever,
        validator: CitationValidator = default_validator,
    ) -> None:
        self.retriever = corpus_retriever
        self.validator = validator
        self.conflict_agent = ConflictAgent()
        self.architecture_agent = ArchitectureAgent()

    def run(
        self,
        baseline: AnalysisBundleResponse,
        request: AmendmentSimulationRequest,
    ) -> AmendmentImpactReport:
        now = datetime.now(timezone.utc).isoformat()
        sim_id = f"SIM-{uuid.uuid4().hex[:8].upper()}"
        clause = request.amendment_clause.strip()
        corpus_status = self.retriever.get_corpus_status()

        prev_conflicts_count = len(baseline.conflict_matrix.conflicts)

        if not corpus_status.verification_available:
            return AmendmentImpactReport(
                simulation_id=sim_id,
                matter_id=baseline.matter_id,
                amendment_clause=clause,
                created_at=now,
                illustrative_only=True,
                evidence_sufficient=False,
                impact_level="Undetermined",
                message=(
                    "Insufficient statutory evidence: no authentic statutory documents are loaded. "
                    "Amendment simulation cannot be verified against a corpus."
                ),
                affected_section_ids=[],
                previous_conflicts_count=prev_conflicts_count,
                updated_conflicts_count=prev_conflicts_count,
                before_summary=f"Baseline had {prev_conflicts_count} recorded conflict item(s) (Illustrative Unverified).",
                after_summary="Illustrative draft only — load statutory corpus documents to evaluate real section impacts.",
                affected_requirements=[],
                updated_conflicts=ConflictMatrixResult(
                    evidence_sufficient=False,
                    message="Insufficient statutory evidence: corpus is empty.",
                    conflicts=[],
                ),
                updated_architecture=ArchitectureResult(
                    evidence_sufficient=False,
                    mandatory_rights_preserved=[],
                    message="Insufficient statutory evidence: corpus is empty.",
                    controls=[],
                ),
                evidence_chain=EvidenceChainSummary(
                    corpus_available=False,
                    verification_status="illustrative_unverified",
                    retrieved_section_ids=[],
                    citation_checks=[],
                    verified_citations_count=0,
                    rejected_citations_count=0,
                    llm_mode="not_invoked",
                    llm_note="Corpus empty; amendment verification disabled.",
                ),
            )

        # 1. Re-run BM25 retrieval using the simulated amendment + baseline feature context
        combined_query = f"{clause} {baseline.intake.feature_name} {baseline.intake.feature_description}"
        retrieved_hits = self.retriever.search(
            query=combined_query,
            top_k=8,
            jurisdictions=(
                [request.target_jurisdiction]
                if request.target_jurisdiction
                else baseline.intake.target_jurisdictions
            ),
            frameworks=(
                [request.target_framework]
                if request.target_framework
                else baseline.intake.target_frameworks
            ),
        )
        if not retrieved_hits:
            retrieved_hits = self.retriever.search(query=combined_query, top_k=8)

        # Merge baseline mapped obligations with newly retrieved statutory sections
        merged_by_id = {m.section_id: m for m in baseline.regulatory_mapping.mappings}
        affected_section_ids: List[str] = []

        for idx, hit in enumerate(retrieved_hits, start=1):
            sid = hit["section_id"]
            affected_section_ids.append(sid)
            if sid not in merged_by_id:
                merged_by_id[sid] = MappedObligation(
                    mapping_id=f"MAP-AMEND-{idx:02d}",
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
                    obligation_type="conditional",
                    applicability_explanation=(
                        f"Re-retrieved under simulated amendment evaluation from {hit['document_name']} {hit['section_number']}."
                    ),
                    relevant_data_types=list(baseline.intake.data_types),
                    retrieval_score=hit["score"],
                )

        # Include a synthetic *simulated* obligation entry strictly marked as a hypothetical amendment
        # when we have retrieved sections to compare against, WITHOUT pretending it came from the corpus!
        affected_set: Set[str] = set(affected_section_ids)
        merged_list = list(merged_by_id.values())

        updated_mapping = MappingResult(
            corpus_available=True,
            evidence_sufficient=len(merged_list) > 0,
            message=f"Re-evaluated {len(merged_list)} corpus section(s) against the simulated amendment.",
            mappings=merged_list,
        )

        # 2. Re-run Conflict Analysis
        updated_conflicts, conflict_llm_mode, conflict_llm_note = self.conflict_agent.run(
            baseline.intake,
            updated_mapping,
        )

        # 3. Re-run Architecture Evaluation
        updated_architecture, arch_llm_mode, arch_llm_note = self.architecture_agent.run(
            baseline.intake,
            updated_mapping,
            updated_conflicts,
        )

        # 4. Compute affected policy requirements (before vs after)
        clause_tokens = set(clause.lower().split())
        affected_reqs: List[AffectedRequirementDelta] = []
        modified_count = 0

        for req in baseline.policy_specification.requirements:
            overlaps_section = any(sid in affected_set for sid in req.evidence_section_ids)
            req_tokens = set(f"{req.title} {req.specification}".lower().split())
            lexical_overlap = len(clause_tokens & req_tokens) >= 2

            if overlaps_section or lexical_overlap:
                modified_count += 1
                affected_reqs.append(
                    AffectedRequirementDelta(
                        requirement_id=req.requirement_id,
                        title=req.title,
                        impact_status="modified",
                        before_text=req.specification,
                        after_text=(
                            f"[Simulated Amendment Impact] Re-evaluate '{req.title}' against hypothetical "
                            f"amendment: \"{clause[:180]}{'...' if len(clause) > 180 else ''}\""
                        ),
                        evidence_section_ids=list(req.evidence_section_ids),
                    )
                )
            else:
                affected_reqs.append(
                    AffectedRequirementDelta(
                        requirement_id=req.requirement_id,
                        title=req.title,
                        impact_status="unaffected",
                        before_text=req.specification,
                        after_text=req.specification,
                        evidence_section_ids=list(req.evidence_section_ids),
                    )
                )

        # Deterministic citation validation on all corpus sections referenced in the re-run
        from ..schemas import CitationVerifyItem

        verify_items = [
            CitationVerifyItem(
                claim_id=f"SIM-CLM-{idx:02d}",
                section_id=m.section_id,
                quoted_text=m.exact_quotation,
            )
            for idx, m in enumerate(merged_list, start=1)
        ]
        verify_res = self.validator.verify_batch(verify_items) if verify_items else None

        updated_conflicts_count = len(updated_conflicts.conflicts)
        if modified_count >= 2 or updated_conflicts_count > prev_conflicts_count:
            impact_level = "High"
        elif modified_count == 1 or len(affected_section_ids) > 0:
            impact_level = "Medium"
        else:
            impact_level = "Low"

        llm_mode = "gemini" if "gemini" in {conflict_llm_mode, arch_llm_mode} else "deterministic_fallback"
        llm_note = f"{conflict_llm_note} | {arch_llm_note}"

        return AmendmentImpactReport(
            simulation_id=sim_id,
            matter_id=baseline.matter_id,
            amendment_clause=clause,
            created_at=now,
            illustrative_only=False,
            evidence_sufficient=updated_mapping.evidence_sufficient,
            impact_level=impact_level,  # type: ignore[arg-type]
            message=(
                f"Simulated amendment evaluated across {len(affected_section_ids)} retrieved corpus section(s); "
                f"{modified_count} existing requirement(s) flagged for review."
            ),
            affected_section_ids=affected_section_ids,
            previous_conflicts_count=prev_conflicts_count,
            updated_conflicts_count=updated_conflicts_count,
            before_summary=(
                f"Baseline policy {baseline.policy_specification.policy_id} had "
                f"{prev_conflicts_count} conflict item(s) and {len(baseline.compliance_architecture.controls)} control(s)."
            ),
            after_summary=(
                f"Simulated re-evaluation yielded {updated_conflicts_count} conflict item(s), "
                f"{len(updated_architecture.controls)} architecture control(s), and "
                f"{modified_count} impacted policy requirement(s) (Impact: {impact_level})."
            ),
            affected_requirements=affected_reqs,
            updated_conflicts=updated_conflicts,
            updated_architecture=updated_architecture,
            evidence_chain=EvidenceChainSummary(
                corpus_available=True,
                verification_status="corpus_checked" if updated_mapping.evidence_sufficient else "insufficient_evidence",
                retrieved_section_ids=[m.section_id for m in merged_list],
                citation_checks=verify_res.results if verify_res else [],
                verified_citations_count=verify_res.verified_count if verify_res else 0,
                rejected_citations_count=verify_res.rejected_count if verify_res else 0,
                llm_mode=llm_mode,  # type: ignore[arg-type]
                llm_note=llm_note,
            ),
        )
