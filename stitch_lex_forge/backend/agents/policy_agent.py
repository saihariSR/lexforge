"""Agent 5: Compliance Policy Specification Agent."""

from __future__ import annotations

from typing import List, Set, Tuple

from pydantic import BaseModel, Field

from ..llm.gemini_client import gemini_client
from ..schemas import (
    ArchitectureResult,
    IntakeProfile,
    MappingResult,
    PolicyRequirement,
    PolicySpecificationResult,
)


class _LLMPolicyReq(BaseModel):
    obligation_level: str
    category: str
    title: str
    specification: str
    evidence_section_ids: List[str] = Field(default_factory=list)
    implementation_guidance: str
    validation_criteria: str


class _LLMPolicyList(BaseModel):
    requirements: List[_LLMPolicyReq] = Field(default_factory=list)


class PolicyAgent:
    """Generates structured technical/policy requirements separating mandatory obligations from recommendations."""

    name = "policy_agent"

    def run(
        self,
        matter_id: str,
        intake: IntakeProfile,
        mapping: MappingResult,
        architecture: ArchitectureResult,
    ) -> Tuple[PolicySpecificationResult, str, str]:
        if not mapping.corpus_available or not mapping.evidence_sufficient or not mapping.mappings:
            rec = PolicyRequirement(
                requirement_id="REQ-REC-01",
                obligation_level="recommendation",
                category="governance",
                title="Ingest Authentic Statutory Corpus Prior to Enforcement",
                specification=(
                    "Illustrative placeholder only: load authentic statutory documents into LexForge "
                    "before deriving binding technical or rights-protection obligations."
                ),
                evidence_section_ids=[],
                implementation_guidance=(
                    "Upload official statutory PDF or text documents via POST /api/corpus/ingest and re-run analysis."
                ),
                validation_criteria="GET /api/corpus/status reports verification_available = true.",
            )
            return (
                PolicySpecificationResult(
                    policy_id=f"POL-{matter_id}",
                    title=f"{intake.feature_name} — Illustrative Policy Draft (Unverified)",
                    illustrative_only=True,
                    mandatory_count=0,
                    recommendation_count=1,
                    requirements=[rec],
                ),
                "not_invoked",
                "Generated illustrative recommendation only because corpus evidence is unavailable.",
            )

        valid_section_ids: Set[str] = {m.section_id for m in mapping.mappings}
        prompt = (
            "Generate a structured compliance engineering policy specification for this feature. "
            "Strictly separate 'mandatory' obligations (MUST have valid evidence_section_ids from the retrieved corpus) "
            "from 'recommendation' best practices.\n"
            f"Feature: {intake.feature_name}\n"
            "Architecture Controls:\n"
            + "\n".join(
                f"- {c.control_id} ({c.layer}): {c.name} -> sections={c.supporting_section_ids}"
                for c in architecture.controls
            )
            + "\nRetrieved Sections:\n"
            + "\n".join(
                f"- {m.section_id} ({m.document_name} {m.section_number}): {m.exact_quotation}"
                for m in mapping.mappings
            )
        )
        llm_out, llm_mode, llm_note = gemini_client.try_generate_structured(prompt, _LLMPolicyList)

        requirements: List[PolicyRequirement] = []
        mand_idx = 0
        rec_idx = 0

        if llm_out is not None:
            for item in llm_out.requirements:
                ev_ids = [sid for sid in item.evidence_section_ids if sid in valid_section_ids]
                level = item.obligation_level if item.obligation_level in {"mandatory", "recommendation"} else "recommendation"
                # Mandatory obligations MUST be backed by at least one retrieved statutory section
                if level == "mandatory" and not ev_ids:
                    level = "recommendation"
                cat = item.category if item.category in {
                    "technical_control", "rights_protection", "governance"
                } else "technical_control"

                if level == "mandatory":
                    mand_idx += 1
                    req_id = f"REQ-MAND-{mand_idx:02d}"
                else:
                    rec_idx += 1
                    req_id = f"REQ-REC-{rec_idx:02d}"

                requirements.append(
                    PolicyRequirement(
                        requirement_id=req_id,
                        obligation_level=level,  # type: ignore[arg-type]
                        category=cat,  # type: ignore[arg-type]
                        title=item.title.strip(),
                        specification=item.specification.strip(),
                        evidence_section_ids=ev_ids,
                        implementation_guidance=item.implementation_guidance.strip(),
                        validation_criteria=item.validation_criteria.strip(),
                    )
                )

        # Deterministic fallback ensuring mandatory vs recommendation separation
        if not requirements:
            for idx, ctrl in enumerate(architecture.controls, start=1):
                if not ctrl.supporting_section_ids:
                    continue
                mand_idx += 1
                category = "rights_protection" if ctrl.layer == "rights_enforcement" else "technical_control"
                requirements.append(
                    PolicyRequirement(
                        requirement_id=f"REQ-MAND-{mand_idx:02d}",
                        obligation_level="mandatory",
                        category=category,  # type: ignore[arg-type]
                        title=ctrl.name,
                        specification=ctrl.description,
                        evidence_section_ids=list(ctrl.supporting_section_ids),
                        implementation_guidance=(
                            f"Deploy {ctrl.name} in the {ctrl.layer} layer and enforce automated policy checks "
                            "before cross-border data egress."
                        ),
                        validation_criteria=(
                            f"Automated integration test confirms {ctrl.control_id} blocks non-compliant flows "
                            "and preserves referenced statutory rights."
                        ),
                    )
                )

            rec_idx += 1
            requirements.append(
                PolicyRequirement(
                    requirement_id=f"REQ-REC-{rec_idx:02d}",
                    obligation_level="recommendation",
                    category="governance",
                    title="Periodic Cross-Jurisdictional DPIA & Counsel Sign-Off",
                    specification=(
                        "Recommended governance control: schedule quarterly compliance-engineering reviews "
                        "whenever model weights, retention windows, or regional endpoints change."
                    ),
                    evidence_section_ids=[],
                    implementation_guidance=(
                        "Attach exported policy JSON/Markdown drafts to internal release-readiness checklists."
                    ),
                    validation_criteria="Signed review record stored before production release.",
                )
            )

        mandatory_count = sum(1 for r in requirements if r.obligation_level == "mandatory")
        recommendation_count = sum(1 for r in requirements if r.obligation_level == "recommendation")

        return (
            PolicySpecificationResult(
                policy_id=f"POL-{matter_id}",
                title=f"{intake.feature_name} — Compliance Control Policy",
                illustrative_only=False,
                mandatory_count=mandatory_count,
                recommendation_count=recommendation_count,
                requirements=requirements,
            ),
            llm_mode,
            llm_note,
        )
