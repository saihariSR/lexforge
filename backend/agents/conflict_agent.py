"""Agent 3: Cross-Jurisdictional Conflict Detection Agent."""

from __future__ import annotations

from typing import Dict, List, Tuple

from pydantic import BaseModel, Field

from ..llm.gemini_client import gemini_client
from ..schemas import ConflictItem, ConflictMatrixResult, IntakeProfile, MappedObligation, MappingResult


class _LLMConflictItem(BaseModel):
    conflict_type: str
    severity: str
    title: str
    left_section_id: str
    right_section_id: str
    explanation: str
    proposed_resolution: str


class _LLMConflictList(BaseModel):
    conflicts: List[_LLMConflictItem] = Field(default_factory=list)


def _pair_conflict_type(left: MappedObligation, right: MappedObligation) -> Tuple[str, str, str, str]:
    l_txt = left.exact_quotation.lower()
    r_txt = right.exact_quotation.lower()

    l_residency = any(k in l_txt for k in ["local", "domestic", "territory", "within", "prohibited", "prohibit", "erasure", "destroy"])
    r_central = any(k in r_txt for k in ["retain", "retention", "audit", "days", "central", "assessment", "export", "transfer"])

    r_residency = any(k in r_txt for k in ["local", "domestic", "territory", "within", "prohibited", "prohibit", "erasure", "destroy"])
    l_central = any(k in l_txt for k in ["retain", "retention", "audit", "days", "central", "assessment", "export", "transfer"])

    if (
        (left.obligation_type == "prohibition" and right.obligation_type in {"conditional", "governance"})
        or (right.obligation_type == "prohibition" and left.obligation_type in {"conditional", "governance"})
        or (l_residency and r_central)
        or (r_residency and l_central)
    ):
        return (
            "direct_conflict",
            "critical",
            f"Direct operational tension between {left.jurisdiction_id} ({left.section_number}) and {right.jurisdiction_id} ({right.section_number}).",
            "Partition raw regulated payloads into regional vaults with local inference/erasure and export only anonymized cryptographic tokens to shared audit ledgers.",
        )

    if left.jurisdiction_id != right.jurisdiction_id or left.obligation_type != right.obligation_type:
        return (
            "conditional_overlap",
            "conditional",
            f"Conditional overlap across {left.jurisdiction_id} ({left.section_number}) and {right.jurisdiction_id} ({right.section_number}) requiring harmonized safeguards.",
            "Apply the strictest applicable technical safeguard (explicit opt-in/opt-out gating, human review escalation, and regional policy tags).",
        )

    return (
        "compatible_obligation",
        "low",
        f"Compatible obligations between {left.section_number} and {right.section_number} that can share unified technical controls.",
        "Implement a shared technical control satisfying both statutory provisions simultaneously.",
    )


class ConflictAgent:
    """Compares retrieved statutory obligations and produces a grounded conflict matrix."""

    name = "conflict_agent"

    def run(
        self,
        intake: IntakeProfile,
        mapping: MappingResult,
    ) -> Tuple[ConflictMatrixResult, str, str]:
        if not mapping.corpus_available or not mapping.evidence_sufficient or not mapping.mappings:
            return (
                ConflictMatrixResult(
                    evidence_sufficient=False,
                    message=(
                        "Insufficient statutory evidence: cannot perform conflict detection without "
                        "retrieved statutory sections from the corpus."
                    ),
                    conflicts=[],
                ),
                "not_invoked",
                "Skipped conflict detection due to empty or insufficient retrieved evidence.",
            )

        if len(mapping.mappings) < 2:
            return (
                ConflictMatrixResult(
                    evidence_sufficient=False,
                    message=(
                        "Insufficient statutory evidence: at least two retrieved statutory sections "
                        "are required to compare cross-jurisdictional obligations."
                    ),
                    conflicts=[],
                ),
                "not_invoked",
                "Only one statutory section retrieved; cross-obligation comparison skipped.",
            )

        by_id: Dict[str, MappedObligation] = {m.section_id: m for m in mapping.mappings}
        valid_ids = set(by_id.keys())

        prompt = (
            "Compare these retrieved statutory obligations for the product feature and identify "
            "direct_conflict, conditional_overlap, or compatible_obligation pairs. "
            "ONLY reference provided section_id values. Never invent citations.\n"
            f"Feature: {intake.feature_name}\n"
            + "\n".join(
                f"- {m.section_id} ({m.jurisdiction_id} / {m.document_name} {m.section_number}): {m.exact_quotation}"
                for m in mapping.mappings
            )
        )
        llm_out, llm_mode, llm_note = gemini_client.try_generate_structured(prompt, _LLMConflictList)

        conflicts: List[ConflictItem] = []
        seen_pairs = set()

        if llm_out is not None:
            for item in llm_out.conflicts:
                if item.left_section_id not in valid_ids or item.right_section_id not in valid_ids:
                    continue
                if item.left_section_id == item.right_section_id:
                    continue
                pair_key = tuple(sorted([item.left_section_id, item.right_section_id]))
                if pair_key in seen_pairs:
                    continue
                seen_pairs.add(pair_key)

                left = by_id[item.left_section_id]
                right = by_id[item.right_section_id]
                c_type = item.conflict_type if item.conflict_type in {
                    "direct_conflict", "conditional_overlap", "compatible_obligation"
                } else "conditional_overlap"
                sev = item.severity if item.severity in {"critical", "conditional", "low"} else (
                    "critical" if c_type == "direct_conflict" else "conditional"
                )
                conflicts.append(
                    ConflictItem(
                        conflict_id=f"CNF-{len(conflicts) + 1:02d}",
                        conflict_type=c_type,  # type: ignore[arg-type]
                        severity=sev,  # type: ignore[arg-type]
                        title=item.title.strip() or f"{left.section_number} vs. {right.section_number}",
                        left_section_id=left.section_id,
                        left_citation=f"{left.document_name} · {left.section_number}",
                        left_obligation=left.exact_quotation,
                        right_section_id=right.section_id,
                        right_citation=f"{right.document_name} · {right.section_number}",
                        right_obligation=right.exact_quotation,
                        evidence_section_ids=[left.section_id, right.section_id],
                        explanation=item.explanation.strip(),
                        proposed_resolution=item.proposed_resolution.strip(),
                    )
                )

        # Deterministic grounded pairing fallback if Gemini didn't produce valid pairs
        if not conflicts:
            items = mapping.mappings[:5]
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    left = items[i]
                    right = items[j]
                    if (
                        left.jurisdiction_id == right.jurisdiction_id
                        and left.document_id == right.document_id
                        and len(conflicts) >= 2
                    ):
                        continue
                    c_type, sev, explanation, resolution = _pair_conflict_type(left, right)
                    conflicts.append(
                        ConflictItem(
                            conflict_id=f"CNF-{len(conflicts) + 1:02d}",
                            conflict_type=c_type,  # type: ignore[arg-type]
                            severity=sev,  # type: ignore[arg-type]
                            title=f"{left.section_number} ({left.jurisdiction_id}) vs. {right.section_number} ({right.jurisdiction_id})",
                            left_section_id=left.section_id,
                            left_citation=f"{left.document_name} · {left.section_number}",
                            left_obligation=left.exact_quotation,
                            right_section_id=right.section_id,
                            right_citation=f"{right.document_name} · {right.section_number}",
                            right_obligation=right.exact_quotation,
                            evidence_section_ids=[left.section_id, right.section_id],
                            explanation=explanation,
                            proposed_resolution=resolution,
                        )
                    )
                    if len(conflicts) >= 4:
                        break
                if len(conflicts) >= 4:
                    break

        direct_cnt = sum(1 for c in conflicts if c.conflict_type == "direct_conflict")
        cond_cnt = sum(1 for c in conflicts if c.conflict_type == "conditional_overlap")
        compat_cnt = sum(1 for c in conflicts if c.conflict_type == "compatible_obligation")

        return (
            ConflictMatrixResult(
                evidence_sufficient=True,
                message=f"Evaluated {len(conflicts)} obligation comparison(s) grounded in retrieved statutory sections.",
                direct_conflicts_count=direct_cnt,
                conditional_overlaps_count=cond_cnt,
                compatible_obligations_count=compat_cnt,
                conflicts=conflicts,
            ),
            llm_mode,
            llm_note,
        )
