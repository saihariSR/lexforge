"""Pydantic v2 request, response, and orchestration schemas for LexForge backend."""

from __future__ import annotations

from typing import Any, List, Literal, Optional
from pydantic import BaseModel, Field


MANDATORY_LEGAL_DISCLAIMER = (
    "LexForge provides compliance-engineering drafts for informational purposes only and does not "
    "constitute formal legal advice. Results are not a substitute for review by qualified legal counsel."
)


class DatabaseStatus(BaseModel):
    status: Literal["ok", "error"]
    path: str
    matters_count: int = 0
    error: Optional[str] = None


class CorpusStatus(BaseModel):
    status: Literal["empty", "ready", "error"]
    corpus_dir: str
    documents_count: int = 0
    chunks_count: int = 0
    verification_available: bool = False
    message: str


class CorpusDocumentSummary(BaseModel):
    document_id: str
    document_name: str
    framework_id: str
    jurisdiction_id: str
    source_citation: str
    file_type: str
    sha256: str
    page_count: Optional[int] = None
    sections_count: int = 0
    ingested_at: str


class CorpusStatusDetail(CorpusStatus):
    documents: List[CorpusDocumentSummary] = Field(default_factory=list)


class StatutorySectionRecord(BaseModel):
    section_id: str
    document_id: str
    document_name: str
    framework_id: str
    jurisdiction_id: str
    section_number: str
    section_title: str = ""
    exact_text: str
    page_number: Optional[int] = None
    source_citation: str
    sha256: str


class TextIngestRequest(BaseModel):
    document_name: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=10)
    framework_id: str = Field(default="unspecified", min_length=1, max_length=100)
    jurisdiction_id: str = Field(default="unspecified", min_length=1, max_length=100)
    source_citation: Optional[str] = Field(default=None, max_length=300)


class IngestResponse(BaseModel):
    document: CorpusDocumentSummary
    sections_extracted: int
    sections: List[StatutorySectionRecord] = Field(default_factory=list)
    corpus_status: CorpusStatus


class CorpusSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=50)
    jurisdictions: Optional[List[str]] = None
    frameworks: Optional[List[str]] = None
    document_id: Optional[str] = None


class CorpusSearchResult(BaseModel):
    section_id: str
    document_id: str
    document_name: str
    framework_id: str
    jurisdiction_id: str
    section_number: str
    section_title: str = ""
    exact_quotation: str
    page_number: Optional[int] = None
    source_citation: str
    sha256: str
    score: float


class CorpusSearchResponse(BaseModel):
    query: str
    corpus_available: bool
    total_results: int
    message: str
    results: List[CorpusSearchResult] = Field(default_factory=list)


class LLMStatus(BaseModel):
    provider: str = "ollama"
    configured: bool
    model: str


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    service: str
    version: str
    python_version: str
    database: DatabaseStatus
    corpus: CorpusStatus
    llm: LLMStatus


class ErrorResponse(BaseModel):
    error: str
    code: str
    detail: Optional[Any] = None


class CitationVerifyItem(BaseModel):
    claim_id: str = Field(..., min_length=1, max_length=100)
    quoted_text: str = Field(default="")
    section_id: Optional[str] = None
    doc_id: Optional[str] = None
    section_number: Optional[str] = None


class CitationVerifyRequest(BaseModel):
    claims: List[CitationVerifyItem] = Field(..., min_length=1)


class CitationCheckResult(BaseModel):
    claim_id: str
    doc_id: Optional[str] = None
    section_id: Optional[str] = None
    document_name: Optional[str] = None
    section_number: Optional[str] = None
    page_number: Optional[int] = None
    source_citation: Optional[str] = None
    sha256: Optional[str] = None
    quoted_text: str
    source_text: Optional[str] = None
    verified: bool = False
    match_score: float = 0.0
    status: Literal["verified", "insufficient_evidence", "rejected", "corpus_unavailable"]
    reason: str


class CitationVerifyResponse(BaseModel):
    corpus_available: bool
    verification_enabled: bool
    message: str
    verified_count: int = 0
    insufficient_count: int = 0
    rejected_count: int = 0
    results: List[CitationCheckResult] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Phase 2 Milestone 3: Multi-Agent Legal Engineering Orchestration Schemas
# ---------------------------------------------------------------------------


class AnalysisRequest(BaseModel):
    feature_name: str = Field(..., min_length=2, max_length=200)
    feature_description: str = Field(..., min_length=10, max_length=8000)
    jurisdictions: List[str] = Field(..., min_length=1)
    frameworks: List[str] = Field(..., min_length=1)


class IntakeProfile(BaseModel):
    feature_name: str
    feature_description: str
    data_types: List[str] = Field(default_factory=list)
    processing_activities: List[str] = Field(default_factory=list)
    purposes: List[str] = Field(default_factory=list)
    target_jurisdictions: List[str] = Field(default_factory=list)
    target_frameworks: List[str] = Field(default_factory=list)
    retention_days: Optional[int] = None
    cross_border_transfer: bool = False
    automated_decisioning: bool = False
    missing_information_warnings: List[str] = Field(default_factory=list)
    search_queries: List[str] = Field(default_factory=list)


class MappedObligation(BaseModel):
    mapping_id: str
    section_id: str
    document_id: str
    document_name: str
    framework_id: str
    jurisdiction_id: str
    section_number: str
    page_number: Optional[int] = None
    source_citation: str
    sha256: str
    exact_quotation: str
    obligation_type: Literal["prohibition", "conditional", "mandatory_right", "governance"]
    applicability_explanation: str
    relevant_data_types: List[str] = Field(default_factory=list)
    retrieval_score: float = 0.0


class MappingResult(BaseModel):
    corpus_available: bool
    evidence_sufficient: bool
    message: str
    mappings: List[MappedObligation] = Field(default_factory=list)


class ConflictItem(BaseModel):
    conflict_id: str
    conflict_type: Literal["direct_conflict", "conditional_overlap", "compatible_obligation"]
    severity: Literal["critical", "conditional", "low"]
    title: str
    left_section_id: str
    left_citation: str
    left_obligation: str
    right_section_id: str
    right_citation: str
    right_obligation: str
    evidence_section_ids: List[str] = Field(min_length=1)
    explanation: str
    proposed_resolution: str


class ConflictMatrixResult(BaseModel):
    evidence_sufficient: bool
    message: str
    direct_conflicts_count: int = 0
    conditional_overlaps_count: int = 0
    compatible_obligations_count: int = 0
    conflicts: List[ConflictItem] = Field(default_factory=list)


class ArchitectureControl(BaseModel):
    control_id: str
    layer: Literal["regional_vault", "security_gate", "audit_ledger", "rights_enforcement"]
    name: str
    description: str
    preserves_mandatory_rights: bool = True
    supporting_section_ids: List[str] = Field(default_factory=list)
    addresses_conflict_ids: List[str] = Field(default_factory=list)


class ArchitectureResult(BaseModel):
    evidence_sufficient: bool
    mandatory_rights_preserved: List[str] = Field(default_factory=list)
    message: str
    controls: List[ArchitectureControl] = Field(default_factory=list)


class PolicyRequirement(BaseModel):
    requirement_id: str
    obligation_level: Literal["mandatory", "recommendation"]
    category: Literal["technical_control", "rights_protection", "governance"]
    title: str
    specification: str
    evidence_section_ids: List[str] = Field(default_factory=list)
    implementation_guidance: str
    validation_criteria: str


class PolicySpecificationResult(BaseModel):
    policy_id: str
    title: str
    illustrative_only: bool
    mandatory_count: int = 0
    recommendation_count: int = 0
    requirements: List[PolicyRequirement] = Field(default_factory=list)


class EvidenceChainSummary(BaseModel):
    corpus_available: bool
    verification_status: Literal["corpus_checked", "insufficient_evidence", "illustrative_unverified"]
    retrieved_section_ids: List[str] = Field(default_factory=list)
    citation_checks: List[CitationCheckResult] = Field(default_factory=list)
    verified_citations_count: int = 0
    rejected_citations_count: int = 0
    llm_mode: Literal["ollama", "gemini", "deterministic_fallback", "not_invoked"]
    llm_note: str = ""


class AnalysisBundleResponse(BaseModel):
    matter_id: str
    created_at: str
    updated_at: str
    illustrative_only: bool
    status_label: str
    legal_disclaimer: str = MANDATORY_LEGAL_DISCLAIMER
    intake: IntakeProfile
    regulatory_mapping: MappingResult
    conflict_matrix: ConflictMatrixResult
    compliance_architecture: ArchitectureResult
    policy_specification: PolicySpecificationResult
    evidence_chain: EvidenceChainSummary


class MatterSummary(BaseModel):
    matter_id: str
    feature_name: str
    jurisdictions: List[str]
    frameworks: List[str]
    status_label: str
    illustrative_only: bool
    direct_conflicts_count: int = 0
    verified_citations_count: int = 0
    created_at: str
    updated_at: str


class MattersListResponse(BaseModel):
    total: int
    illustrative_notice: str
    legal_disclaimer: str = MANDATORY_LEGAL_DISCLAIMER
    matters: List[MatterSummary] = Field(default_factory=list)


class DashboardResponse(BaseModel):
    total_analyses: int
    corpus_documents_count: int
    corpus_sections_count: int
    corpus_verification_available: bool
    total_conflicts_detected: int
    critical_conflicts_count: int
    verified_citations_count: int
    rejected_citations_count: int
    illustrative_only: bool
    notice: str
    legal_disclaimer: str = MANDATORY_LEGAL_DISCLAIMER
    recent_matters: List[MatterSummary] = Field(default_factory=list)


class AmendmentSimulationRequest(BaseModel):
    matter_id: str = Field(..., min_length=1, max_length=100)
    amendment_clause: str = Field(..., min_length=10, max_length=4000)
    target_framework: Optional[str] = Field(default=None, max_length=100)
    target_jurisdiction: Optional[str] = Field(default=None, max_length=100)


class AffectedRequirementDelta(BaseModel):
    requirement_id: str
    title: str
    impact_status: Literal["modified", "new_obligation", "unaffected"]
    before_text: str
    after_text: str
    evidence_section_ids: List[str] = Field(default_factory=list)


class AmendmentImpactReport(BaseModel):
    simulation_id: str
    matter_id: str
    amendment_clause: str
    created_at: str
    illustrative_only: bool
    evidence_sufficient: bool
    impact_level: Literal["High", "Medium", "Low", "Undetermined"]
    message: str
    legal_disclaimer: str = MANDATORY_LEGAL_DISCLAIMER
    affected_section_ids: List[str] = Field(default_factory=list)
    previous_conflicts_count: int
    updated_conflicts_count: int
    before_summary: str
    after_summary: str
    affected_requirements: List[AffectedRequirementDelta] = Field(default_factory=list)
    updated_conflicts: ConflictMatrixResult
    updated_architecture: ArchitectureResult
    evidence_chain: EvidenceChainSummary
