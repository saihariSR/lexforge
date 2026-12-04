"""Agent 4: Compliance Technical Architecture Agent."""

from __future__ import annotations

from typing import Dict, List, Set, Tuple

from pydantic import BaseModel, Field

from ..llm.gemini_client import gemini_client
from ..schemas import (
    ArchitectureControl,
    ArchitectureResult,
    ConflictMatrixResult,
    IntakeProfile,
    MappingResult,
)


class _LLMControl(BaseModel):
    layer: str
    name: str
    description: str
    supporting_section_ids: List[str] = Field(default_factory=list)
    addresses_conflict_ids: List[str] = Field(default_factory=list)


class _LLMArchitecture(BaseModel):
    controls: List[_LLMControl] = Field(default_factory=list)


def _detect_mandatory_rights(mapping: MappingResult) -> List[Tuple[str, str]]:
    """Identify mandatory statutory rights from retrieved sections so they are never omitted."""
    rights_found: List[Tuple[str, str]] = []
    for m in mapping.mappings:
        txt = m.exact_quotation.lower()
        if any(k in txt for k in ["erasure", "erase", "delete", "deletion", "destroy", "destruction"]):
            rights_found.append(("Right to Erasure / Key Destruction", m.section_id))
        if any(k in txt for k in ["consent", "explicit consent"]):
            rights_found.append(("Explicit Consent Gate", m.section_id))
        if any(k in txt for k in ["opt out", "opt-out", "object"]):
            rights_found.append(("Automated Decision Opt-Out", m.section_id))
        if any(k in txt for k in ["human", "oversight", "review", "explanation"]):
            rights_found.append(("Human-in-the-Loop Oversight", m.section_id))
    return rights_found


class ArchitectureAgent:
    """Proposes technical controls and workarounds mapped to supporting statutory evidence."""

    name = "architecture_agent"

    def run(
        self,
        intake: IntakeProfile,
        mapping: MappingResult,
        conflicts: ConflictMatrixResult,
    ) -> Tuple[ArchitectureResult, str, str]:
        if not mapping.corpus_available or not mapping.evidence_sufficient or not mapping.mappings:
            return (
                ArchitectureResult(
                    evidence_sufficient=False,
                    mandatory_rights_preserved=[],
                    message=(
                        "Insufficient statutory evidence: technical architecture controls require "
                        "retrieved statutory obligations from the corpus."
                    ),
                    controls=[],
                ),
                "not_invoked",
                "Skipped architecture synthesis due to insufficient statutory evidence.",
            )

        valid_section_ids: Set[str] = {m.section_id for m in mapping.mappings}
        valid_conflict_ids: Set[str] = {c.conflict_id for c in conflicts.conflicts}
        detected_rights = _detect_mandatory_rights(mapping)
        preserved_right_names = list(dict.fromkeys(r[0] for r in detected_rights))
        rights_section_ids = list(dict.fromkeys(r[1] for r in detected_rights))

        prompt = (
            "Propose technical compliance architecture controls for this product feature. "
            "Every control MUST reference valid supporting_section_ids from the retrieved sections "
            "and MUST NEVER weaken or omit mandatory rights.\n"
            f"Feature: {intake.feature_name}\n"
            f"Jurisdictions: {', '.join(intake.target_jurisdictions)}\n"
            f"Preserved Rights: {', '.join(preserved_right_names) or 'Standard Statutory Safeguards'}\n"
            "Retrieved Sections:\n"
            + "\n".join(
                f"- {m.section_id} ({m.document_name} {m.section_number}): {m.exact_quotation}"
                for m in mapping.mappings
            )
            + "\nDetected Conflicts:\n"
            + "\n".join(f"- {c.conflict_id}: {c.title}" for c in conflicts.conflicts)
        )
        llm_out, llm_mode, llm_note = gemini_client.try_generate_structured(prompt, _LLMArchitecture)

        controls: List[ArchitectureControl] = []
        if llm_out is not None:
            for item in llm_out.controls:
                sec_ids = [sid for sid in item.supporting_section_ids if sid in valid_section_ids]
                if not sec_ids:
                    continue
                cnf_ids = [cid for cid in item.addresses_conflict_ids if cid in valid_conflict_ids]
                layer = item.layer if item.layer in {
                    "regional_vault", "security_gate", "audit_ledger", "rights_enforcement"
                } else "security_gate"
                controls.append(
                    ArchitectureControl(
                        control_id=f"ARCH-{len(controls) + 1:02d}",
                        layer=layer,  # type: ignore[arg-type]
                        name=item.name.strip(),
                        description=item.description.strip(),
                        preserves_mandatory_rights=True,
                        supporting_section_ids=sec_ids,
                        addresses_conflict_ids=cnf_ids,
                    )
                )

        # Deterministic baseline controls if LLM unavailable or omitted controls
        if not controls:
            all_sec_ids = [m.section_id for m in mapping.mappings]
            all_cnf_ids = [c.conflict_id for c in conflicts.conflicts]

            controls.append(
                ArchitectureControl(
                    control_id="ARCH-01",
                    layer="regional_vault",
                    name="Regional Data Partitioning & Local Inference Vaults",
                    description=(
                        f"Partitions regulated payloads ({', '.join(intake.data_types)}) by data-subject "
                        f"jurisdiction ({', '.join(intake.target_jurisdictions)}) so raw identifiers never leave "
                        "restricted regional enclaves."
                    ),
                    preserves_mandatory_rights=True,
                    supporting_section_ids=all_sec_ids[:3],
                    addresses_conflict_ids=[
                        c.conflict_id for c in conflicts.conflicts if c.conflict_type == "direct_conflict"
                    ] or all_cnf_ids[:1],
                )
            )
            controls.append(
                ArchitectureControl(
                    control_id="ARCH-02",
                    layer="security_gate",
                    name="Attribute-Based Access Control (ABAC) & Tokenized Egress Gate",
                    description=(
                        "Enforces purpose-limitation claims on API tokens, blocks cross-border raw PII/biometric "
                        "egress, and forwards only irreversible tokenized risk signals."
                    ),
                    preserves_mandatory_rights=True,
                    supporting_section_ids=all_sec_ids[:4],
                    addresses_conflict_ids=all_cnf_ids,
                )
            )
            controls.append(
                ArchitectureControl(
                    control_id="ARCH-03",
                    layer="audit_ledger",
                    name="Regional KMS Crypto-Shredding & Immutable Audit Ledger",
                    description=(
                        "Encrypts regional subject records with per-subject DEKs wrapped by regional HSMs to "
                        "support erasure without corrupting tokenized audit trails."
                    ),
                    preserves_mandatory_rights=True,
                    supporting_section_ids=all_sec_ids[:4],
                    addresses_conflict_ids=all_cnf_ids,
                )
            )

        # Guarantee a mandatory rights enforcement control is NEVER omitted when rights obligations exist
        has_rights_layer = any(c.layer == "rights_enforcement" for c in controls)
        if detected_rights and not has_rights_layer:
            controls.append(
                ArchitectureControl(
                    control_id=f"ARCH-{len(controls) + 1:02d}",
                    layer="rights_enforcement",
                    name="Mandatory Statutory Rights Enforcement Gate",
                    description=(
                        "Enforces non-waivable subject rights detected in the retrieved corpus: "
                        + ", ".join(preserved_right_names)
                        + ". Must never be bypassed by fraud or optimization paths."
                    ),
                    preserves_mandatory_rights=True,
                    supporting_section_ids=rights_section_ids,
                    addresses_conflict_ids=[c.conflict_id for c in conflicts.conflicts],
                )
            )

        return (
            ArchitectureResult(
                evidence_sufficient=True,
                mandatory_rights_preserved=preserved_right_names,
                message=(
                    f"Proposed {len(controls)} technical architecture control(s) mapped to "
                    "retrieved statutory evidence."
                ),
                controls=controls,
            ),
            llm_mode,
            llm_note,
        )
