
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
    """Generates structured policy requirements with evidence traceability."""

    name = "policy_agent"

    def run(
        self,
        matter_id: str,
        intake: IntakeProfile,
        mapping: MappingResult,
        architecture: ArchitectureResult,
    ) -> Tuple[PolicySpecificationResult, str, str]:

        if (
            not mapping.corpus_available
            or not mapping.evidence_sufficient
            or not mapping.mappings
        ):
            rec = PolicyRequirement(
                requirement_id="REQ-REC-01",
                obligation_level="recommendation",
                category="governance",
                title="Ingest Authentic Statutory Corpus Prior to Enforcement",
                specification=(
                    "Illustrative placeholder only: load authentic statutory documents "
                    "before deriving binding technical or rights-protection obligations."
                ),
                evidence_section_ids=[],
                implementation_guidance=(
                    "Upload official statutory documents and rerun analysis."
                ),
                validation_criteria=(
                    "Corpus status confirms documents have been ingested."
                ),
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
                "Generated illustrative recommendation because corpus evidence is unavailable.",
            )

        valid_section_ids: Set[str] = {
            m.section_id for m in mapping.mappings
        }

        mandatory_section_ids: Set[str] = {
            m.section_id
            for m in mapping.mappings
            if m.obligation_type in {"prohibition", "mandatory_right"}
        }

        prompt = (
            "Generate a structured compliance engineering policy specification. "
            "Separate mandatory obligations from recommendations. "
            "Only classify an obligation as mandatory when its retrieved source "
            "explicitly supports that classification. Never invent legal citations.\n"
            f"Feature: {intake.feature_name}\n"
            "Architecture Controls:\n"
            + "\n".join(
                f"- {c.control_id} ({c.layer}): {c.name} "
                f"-> sections={c.supporting_section_ids}"
                for c in architecture.controls
            )
            + "\nRetrieved Sections:\n"
            + "\n".join(
                f"- {m.section_id} ({m.document_name} {m.section_number}) "
                f"[{m.obligation_type}]: {m.exact_quotation}"
                for m in mapping.mappings
            )
        )

        llm_out, llm_mode, llm_note = (
            gemini_client.try_generate_structured(prompt, _LLMPolicyList)
        )

        requirements: List[PolicyRequirement] = []
        mand_idx = 0
        rec_idx = 0

        # Process LLM-generated requirements.
        if llm_out is not None:
            for item in llm_out.requirements:

                ev_ids = [
                    sid
                    for sid in item.evidence_section_ids
                    if sid in valid_section_ids
                ]

                level = (
                    item.obligation_level
                    if item.obligation_level in {"mandatory", "recommendation"}
                    else "recommendation"
                )

                # Mandatory requirements need explicitly classified evidence.
                if level == "mandatory":
                    ev_ids = [
                        sid
                        for sid in ev_ids
                        if sid in mandatory_section_ids
                    ]

                    if not ev_ids:
                        level = "recommendation"

                category = (
                    item.category
                    if item.category in {
                        "technical_control",
                        "rights_protection",
                        "governance",
                    }
                    else "technical_control"
                )

                if level == "mandatory":
                    mand_idx += 1
                    req_id = f"REQ-MAND-{mand_idx:02d}"
                else:
                    rec_idx += 1
                    req_id = f"REQ-REC-{rec_idx:02d}"

                requirements.append(
                    PolicyRequirement(
                        requirement_id=req_id,
                        obligation_level=level,
                        category=category,
                        title=item.title.strip(),
                        specification=item.specification.strip(),
                        evidence_section_ids=ev_ids,
                        implementation_guidance=item.implementation_guidance.strip(),
                        validation_criteria=item.validation_criteria.strip(),
                    )
                )

        # Add evidence-grounded mandatory requirements if the LLM omitted them.
        if not any(
            r.obligation_level == "mandatory"
            for r in requirements
        ):
            for m in mapping.mappings:
                if m.obligation_type not in {
                    "prohibition",
                    "mandatory_right",
                }:
                    continue

                mand_idx += 1

                requirements.append(
                    PolicyRequirement(
                        requirement_id=f"REQ-MAND-{mand_idx:02d}",
                        obligation_level="mandatory",
                        category=(
                            "rights_protection"
                            if m.obligation_type == "mandatory_right"
                            else "technical_control"
                        ),
                        title=f"Evidence-backed obligation: {m.section_number}",
                        specification=(
                            "Retrieved source text: " + m.exact_quotation
                        ),
                        evidence_section_ids=[m.section_id],
                        implementation_guidance=(
                            "Translate this retrieved obligation into an "
                            "implementation control after jurisdiction-specific "
                            "legal review."
                        ),
                        validation_criteria=(
                            "Verify implementation against the retrieved source "
                            "and applicable jurisdiction."
                        ),
                    )
                )

        # Ensure at least one clearly labelled recommendation exists.
        if not any(
            r.obligation_level == "recommendation"
            for r in requirements
        ):
            rec_idx += 1

            requirements.append(
                PolicyRequirement(
                    requirement_id=f"REQ-REC-{rec_idx:02d}",
                    obligation_level="recommendation",
                    category="governance",
                    title="Periodic Compliance Review",
                    specification=(
                        "Recommended engineering practice: periodically review "
                        "compliance controls when data flows, retention settings, "
                        "or regional endpoints change."
                    ),
                    evidence_section_ids=[],
                    implementation_guidance=(
                        "Include compliance review in the release-readiness process."
                    ),
                    validation_criteria=(
                        "Maintain a documented review record."
                    ),
                )
            )

        mandatory_count = sum(
            1 for r in requirements
            if r.obligation_level == "mandatory"
        )

        recommendation_count = sum(
            1 for r in requirements
            if r.obligation_level == "recommendation"
        )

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
