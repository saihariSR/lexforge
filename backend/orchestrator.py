"""Central multi-agent orchestrator maintaining a traceable evidence chain."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Set

from .agents.amendment_agent import AmendmentAgent
from .agents.architecture_agent import ArchitectureAgent
from .agents.conflict_agent import ConflictAgent
from .agents.intake_agent import IntakeAgent, IntakeValidationError
from .agents.mapping_agent import MappingAgent
from .agents.policy_agent import PolicyAgent
from .config import settings
from .retrieval.retriever import StatutoryRetriever, retriever as default_retriever
from .schemas import (
    AmendmentImpactReport,
    AmendmentSimulationRequest,
    AnalysisBundleResponse,
    AnalysisRequest,
    CitationVerifyItem,
    DashboardResponse,
    EvidenceChainSummary,
    MatterSummary,
    MattersListResponse,
)
from .storage import (
    get_matter_bundle,
    list_matter_bundles,
    save_amendment_simulation,
    save_analysis_bundle,
)
from .validation.citation_validator import CitationValidator, citation_validator as default_validator


class MatterNotFoundError(LookupError):
    """Raised when a requested matter_id is not present in SQLite."""


class LexForgeOrchestrator:
    """Coordinates all six specialized agents and deterministic citation validation."""

    def __init__(
        self,
        corpus_retriever: StatutoryRetriever = default_retriever,
        validator: CitationValidator = default_validator,
    ) -> None:
        self.retriever = corpus_retriever
        self.validator = validator
        self.intake_agent = IntakeAgent()
        self.mapping_agent = MappingAgent(corpus_retriever=self.retriever)
        self.conflict_agent = ConflictAgent()
        self.architecture_agent = ArchitectureAgent()
        self.policy_agent = PolicyAgent()
        self.amendment_agent = AmendmentAgent(
            corpus_retriever=self.retriever,
            validator=self.validator,
        )

    def readiness_summary(self) -> Dict[str, Any]:
        corpus_status = self.retriever.get_corpus_status()
        return {
            "agents_registered": [
                self.intake_agent.name,
                self.mapping_agent.name,
                self.conflict_agent.name,
                self.architecture_agent.name,
                self.policy_agent.name,
                self.amendment_agent.name,
            ],
            "corpus_verification_available": corpus_status.verification_available,
            "validator": type(self.validator).__name__,
        }

    def run_analysis(self, request: AnalysisRequest) -> AnalysisBundleResponse:
        now = datetime.now(timezone.utc).isoformat()
        matter_id = f"LF-{datetime.now(timezone.utc).strftime('%Y')}-{uuid.uuid4().hex[:6].upper()}"

        # Ensure corpus index is synced with storage/disk
        corpus_status = self.retriever.load()

        # 1. Intake Agent
        intake, intake_llm_mode, intake_llm_note = self.intake_agent.run(request)

        # 2. Regulatory Mapping Agent (BM25 retrieval)
        mapping, map_llm_mode, map_llm_note = self.mapping_agent.run(intake)

        # 3. Conflict Detection Agent
        conflicts, cnf_llm_mode, cnf_llm_note = self.conflict_agent.run(intake, mapping)

        # Enforce traceable evidence chain: discard any conflict referencing unretrieved sections
        retrieved_ids: Set[str] = {m.section_id for m in mapping.mappings}
        if conflicts.conflicts:
            grounded_conflicts = [
                c
                for c in conflicts.conflicts
                if c.evidence_section_ids and all(sid in retrieved_ids for sid in c.evidence_section_ids)
            ]
            conflicts.conflicts = grounded_conflicts
            conflicts.direct_conflicts_count = sum(
                1 for c in grounded_conflicts if c.conflict_type == "direct_conflict"
            )
            conflicts.conditional_overlaps_count = sum(
                1 for c in grounded_conflicts if c.conflict_type == "conditional_overlap"
            )
            conflicts.compatible_obligations_count = sum(
                1 for c in grounded_conflicts if c.conflict_type == "compatible_obligation"
            )

        # 4. Architecture Agent
        architecture, arch_llm_mode, arch_llm_note = self.architecture_agent.run(
            intake, mapping, conflicts
        )

        # 5. Policy Specification Agent
        policy, pol_llm_mode, pol_llm_note = self.policy_agent.run(
            matter_id, intake, mapping, architecture
        )

        # Deterministic Citation Validation across all mapped citations
        verify_items = [
            CitationVerifyItem(
                claim_id=m.mapping_id,
                section_id=m.section_id,
                quoted_text=m.exact_quotation,
            )
            for m in mapping.mappings
        ]
        verify_resp = (
            self.validator.verify_batch(verify_items)
            if verify_items
            else None
        )

        citation_checks = verify_resp.results if verify_resp else []
        verified_count = verify_resp.verified_count if verify_resp else 0
        rejected_count = verify_resp.rejected_count if verify_resp else 0

        # If any mapped citation failed deterministic validation, filter it from verified evidence
        if citation_checks:
            rejected_section_ids = {
                chk.section_id for chk in citation_checks if chk.status == "rejected" and chk.section_id
            }
            if rejected_section_ids:
                mapping.mappings = [
                    m for m in mapping.mappings if m.section_id not in rejected_section_ids
                ]
                retrieved_ids = {m.section_id for m in mapping.mappings}

        illustrative_only = not corpus_status.verification_available
        if illustrative_only:
            verification_status = "illustrative_unverified"
            status_label = "Illustrative Draft (Corpus Empty)"
        elif not mapping.evidence_sufficient:
            verification_status = "insufficient_evidence"
            status_label = "Insufficient Statutory Evidence"
        elif conflicts.direct_conflicts_count > 0:
            verification_status = "corpus_checked"
            status_label = f"{conflicts.direct_conflicts_count} Direct Conflict(s) · Corpus-Checked"
        elif conflicts.conditional_overlaps_count > 0:
            verification_status = "corpus_checked"
            status_label = f"{conflicts.conditional_overlaps_count} Conditional Overlap(s) · Corpus-Checked"
        else:
            verification_status = "corpus_checked"
            status_label = "Corpus-Checked · No Direct Conflicts"

        modes = {intake_llm_mode, map_llm_mode, cnf_llm_mode, arch_llm_mode, pol_llm_mode}
        llm_mode = "ollama" if "ollama" in modes else (
    "gemini" if "gemini" in modes else (
        "deterministic_fallback"
        if "deterministic_fallback" in modes
        else "not_invoked"
    )
)
        llm_notes = [n for n in [intake_llm_note, map_llm_note, cnf_llm_note, arch_llm_note, pol_llm_note] if n]

        evidence_chain = EvidenceChainSummary(
            corpus_available=corpus_status.verification_available,
            verification_status=verification_status,  # type: ignore[arg-type]
            retrieved_section_ids=sorted(retrieved_ids),
            citation_checks=citation_checks,
            verified_citations_count=verified_count,
            rejected_citations_count=rejected_count,
            llm_mode=llm_mode,  # type: ignore[arg-type]
            llm_note=" | ".join(dict.fromkeys(llm_notes)),
        )

        bundle = AnalysisBundleResponse(
            matter_id=matter_id,
            created_at=now,
            updated_at=now,
            illustrative_only=illustrative_only,
            status_label=status_label,
            intake=intake,
            regulatory_mapping=mapping,
            conflict_matrix=conflicts,
            compliance_architecture=architecture,
            policy_specification=policy,
            evidence_chain=evidence_chain,
        )

        save_analysis_bundle(
            matter_id=matter_id,
            feature_name=intake.feature_name,
            feature_description=intake.feature_description,
            jurisdictions=intake.target_jurisdictions,
            frameworks=intake.target_frameworks,
            status_label=status_label,
            corpus_checked=not illustrative_only and mapping.evidence_sufficient,
            bundle_dict=bundle.model_dump(),
            created_at=now,
            updated_at=now,
            db_path=self.retriever.db_path or settings.db_path,
        )

        return bundle

    def simulate_amendment(self, request: AmendmentSimulationRequest) -> AmendmentImpactReport:
        db_target = self.retriever.db_path or settings.db_path
        raw_bundle = get_matter_bundle(request.matter_id, db_path=db_target)
        if raw_bundle is None:
            raise MatterNotFoundError(f"Matter '{request.matter_id}' was not found.")

        self.retriever.load()
        baseline = AnalysisBundleResponse.model_validate(raw_bundle)
        report = self.amendment_agent.run(baseline, request)

        save_amendment_simulation(
            matter_id=request.matter_id,
            clause_text=request.amendment_clause,
            result_dict=report.model_dump(),
            created_at=report.created_at,
            db_path=db_target,
        )
        return report

    def get_matter(self, matter_id: str) -> AnalysisBundleResponse:
        db_target = self.retriever.db_path or settings.db_path
        raw = get_matter_bundle(matter_id, db_path=db_target)
        if raw is None:
            raise MatterNotFoundError(f"Matter '{matter_id}' was not found.")
        return AnalysisBundleResponse.model_validate(raw)

    def list_matters(self) -> MattersListResponse:
        db_target = self.retriever.db_path or settings.db_path
        bundles = [AnalysisBundleResponse.model_validate(b) for b in list_matter_bundles(db_path=db_target)]
        summaries = [self._to_summary(b) for b in bundles]
        notice = (
            "No persisted analyses yet. Submit POST /api/analyze to create an analysis record."
            if not summaries
            else "Showing persisted compliance-engineering analyses from SQLite."
        )
        return MattersListResponse(
            total=len(summaries),
            illustrative_notice=notice,
            matters=summaries,
        )

    def get_dashboard(self) -> DashboardResponse:
        db_target = self.retriever.db_path or settings.db_path
        corpus_status = self.retriever.load()
        bundles = [AnalysisBundleResponse.model_validate(b) for b in list_matter_bundles(db_path=db_target)]
        summaries = [self._to_summary(b) for b in bundles]

        total_conflicts = sum(len(b.conflict_matrix.conflicts) for b in bundles)
        critical_conflicts = sum(b.conflict_matrix.direct_conflicts_count for b in bundles)
        verified_citations = sum(b.evidence_chain.verified_citations_count for b in bundles)
        rejected_citations = sum(b.evidence_chain.rejected_citations_count for b in bundles)

        illustrative_only = not corpus_status.verification_available
        if illustrative_only:
            notice = (
                "Statutory corpus is empty. Legal verification is disabled and any empty-corpus "
                "outputs are illustrative drafts only."
            )
        else:
            notice = (
                f"Statutory corpus ready ({corpus_status.documents_count} document(s), "
                f"{corpus_status.chunks_count} section(s)). Citations are checked deterministically "
                "against loaded corpus text."
            )

        return DashboardResponse(
            total_analyses=len(bundles),
            corpus_documents_count=corpus_status.documents_count,
            corpus_sections_count=corpus_status.chunks_count,
            corpus_verification_available=corpus_status.verification_available,
            total_conflicts_detected=total_conflicts,
            critical_conflicts_count=critical_conflicts,
            verified_citations_count=verified_citations,
            rejected_citations_count=rejected_citations,
            illustrative_only=illustrative_only,
            notice=notice,
            recent_matters=summaries[:10],
        )

    @staticmethod
    def _to_summary(bundle: AnalysisBundleResponse) -> MatterSummary:
        return MatterSummary(
            matter_id=bundle.matter_id,
            feature_name=bundle.intake.feature_name,
            jurisdictions=bundle.intake.target_jurisdictions,
            frameworks=bundle.intake.target_frameworks,
            status_label=bundle.status_label,
            illustrative_only=bundle.illustrative_only,
            direct_conflicts_count=bundle.conflict_matrix.direct_conflicts_count,
            verified_citations_count=bundle.evidence_chain.verified_citations_count,
            created_at=bundle.created_at,
            updated_at=bundle.updated_at,
        )


orchestrator = LexForgeOrchestrator()
