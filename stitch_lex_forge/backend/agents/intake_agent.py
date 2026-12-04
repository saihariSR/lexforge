"""Agent 1: Feature & Data-Flow Intake Agent."""

from __future__ import annotations

import re
from typing import List, Optional, Tuple

from pydantic import BaseModel, Field

from ..llm.gemini_client import gemini_client
from ..schemas import AnalysisRequest, IntakeProfile


class IntakeValidationError(ValueError):
    """Raised when required product feature details are missing or invalid."""


class _LLMIntakeExtraction(BaseModel):
    data_types: List[str] = Field(default_factory=list)
    processing_activities: List[str] = Field(default_factory=list)
    purposes: List[str] = Field(default_factory=list)
    retention_days: Optional[int] = None
    cross_border_transfer: bool = False
    automated_decisioning: bool = False
    search_queries: List[str] = Field(default_factory=list)


_DATA_TYPE_KEYWORDS = {
    "biometric_data": ["biometric", "facial", "liveness", "fingerprint", "voiceprint", "iris"],
    "health_data": ["health", "medical", "patient", "ehr", "clinical", "diagnosis"],
    "personal_identifiers": ["pii", "personal data", "personal information", "identifier", "email", "sso", "employee"],
    "device_telemetry": ["telemetry", "device", "ip address", "behavioral", "session"],
    "financial_data": ["credit", "payroll", "tax", "ledger", "payment", "fraud", "fincen"],
}

_ACTIVITY_KEYWORDS = {
    "collection": ["collect", "intake", "capture", "stream", "ingest"],
    "cross_border_transfer": ["cross-border", "transfer", "export", "centralized", "streamed", "sync", "outside"],
    "ml_inference": ["inference", "ml", "model", "llm", "ai", "scoring", "retraining"],
    "retention_storage": ["retain", "retention", "stored", "storage", "vault", "archive", "days"],
    "automated_decisioning": ["automated", "blocking", "lockout", "denial", "triage", "profiling", "scoring"],
}

_PURPOSE_KEYWORDS = {
    "fraud_prevention": ["fraud", "security", "authentication", "sso", "liveness", "anomaly"],
    "model_training": ["retraining", "training", "model"],
    "audit_compliance": ["audit", "dispute", "ledger", "logging"],
    "clinical_triage": ["triage", "patient", "symptom"],
    "payroll_operations": ["payroll", "compensation", "tax"],
}


class IntakeAgent:
    """Validates product feature details and extracts structured data-flow signals."""

    name = "intake_agent"

    def run(self, request: AnalysisRequest) -> Tuple[IntakeProfile, str, str]:
        feature_name = request.feature_name.strip()
        feature_desc = request.feature_description.strip()
        jurisdictions = [j.strip() for j in request.jurisdictions if j.strip()]
        frameworks = [f.strip() for f in request.frameworks if f.strip()]

        if len(feature_name) < 2:
            raise IntakeValidationError("Feature name must contain at least 2 non-whitespace characters.")
        if len(feature_desc) < 10:
            raise IntakeValidationError(
                "Product feature description must contain at least 10 non-whitespace characters."
            )
        if not jurisdictions:
            raise IntakeValidationError("At least one target jurisdiction is required.")
        if not frameworks:
            raise IntakeValidationError("At least one target regulatory framework is required.")

        text_lower = f"{feature_name} {feature_desc}".lower()

        # Deterministic baseline extraction
        data_types = [
            key
            for key, terms in _DATA_TYPE_KEYWORDS.items()
            if any(term in text_lower for term in terms)
        ] or ["unspecified_personal_data"]

        activities = [
            key
            for key, terms in _ACTIVITY_KEYWORDS.items()
            if any(term in text_lower for term in terms)
        ] or ["processing"]

        purposes = [
            key
            for key, terms in _PURPOSE_KEYWORDS.items()
            if any(term in text_lower for term in terms)
        ] or ["service_delivery"]

        retention_match = re.search(r"(\d+)\s*[- ]?\s*day", text_lower)
        retention_days = int(retention_match.group(1)) if retention_match else None

        cross_border = "cross_border_transfer" in activities or len(jurisdictions) > 1
        automated = "automated_decisioning" in activities or "ml_inference" in activities

        missing_warnings: List[str] = []
        if retention_days is None:
            missing_warnings.append("Retention window (in days) was not explicitly specified.")
        if data_types == ["unspecified_personal_data"]:
            missing_warnings.append("Specific regulated data categories (e.g., PII, biometrics, health) were not explicitly named.")
        if not any(term in text_lower for term in ["region", "eu", "us", "china", "prc", "uk", "local", "enclave", "cloud"]):
            missing_warnings.append("Hosting/storage region details were not explicitly specified.")

        queries = self._build_search_queries(feature_name, feature_desc, data_types, activities)

        # Optional Gemini enrichment (never fabricates legal citations)
        prompt = (
            "Extract structured engineering attributes from this product feature description. "
            "Do NOT cite laws or statutes. Return JSON only.\n"
            f"Feature Name: {feature_name}\n"
            f"Description: {feature_desc}\n"
            f"Target Jurisdictions: {', '.join(jurisdictions)}\n"
            f"Target Frameworks: {', '.join(frameworks)}"
        )
        llm_out, llm_mode, llm_note = gemini_client.try_generate_structured(prompt, _LLMIntakeExtraction)
        if llm_out is not None:
            if llm_out.data_types:
                data_types = llm_out.data_types[:8]
            if llm_out.processing_activities:
                activities = llm_out.processing_activities[:8]
            if llm_out.purposes:
                purposes = llm_out.purposes[:8]
            if llm_out.retention_days is not None:
                retention_days = llm_out.retention_days
            cross_border = llm_out.cross_border_transfer or cross_border
            automated = llm_out.automated_decisioning or automated
            if llm_out.search_queries:
                queries = list(dict.fromkeys(llm_out.search_queries + queries))[:6]

        profile = IntakeProfile(
            feature_name=feature_name,
            feature_description=feature_desc,
            data_types=data_types,
            processing_activities=activities,
            purposes=purposes,
            target_jurisdictions=jurisdictions,
            target_frameworks=frameworks,
            retention_days=retention_days,
            cross_border_transfer=cross_border,
            automated_decisioning=automated,
            missing_information_warnings=missing_warnings,
            search_queries=queries,
        )
        return profile, llm_mode, llm_note

    def _build_search_queries(
        self,
        feature_name: str,
        feature_desc: str,
        data_types: List[str],
        activities: List[str],
    ) -> List[str]:
        queries = [f"{feature_name} {feature_desc}"]
        concept_query = " ".join(
            term.replace("_", " ") for term in (data_types + activities)
        ).strip()
        if concept_query:
            queries.append(concept_query)
        return queries[:4]
