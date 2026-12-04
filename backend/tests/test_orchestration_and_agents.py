"""Automated tests for the 6-agent orchestration pipeline, conflict matrix, amendment impact, and safety rules."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.config import settings
from backend.llm.gemini_client import gemini_client
from backend.main import app
from backend.orchestrator import orchestrator
from backend.retrieval.retriever import retriever
from backend.schemas import MANDATORY_LEGAL_DISCLAIMER


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    db_file = tmp_path / "test_orch.db"
    corpus_dir = tmp_path / "corpus"
    corpus_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "db_path", db_file)
    monkeypatch.setattr(settings, "corpus_dir", corpus_dir)
    monkeypatch.setattr(retriever, "db_path", db_file)
    monkeypatch.setattr(retriever, "corpus_dir", corpus_dir)
    monkeypatch.setattr(orchestrator.retriever, "db_path", db_file)
    monkeypatch.setattr(orchestrator.retriever, "corpus_dir", corpus_dir)
    # Keep deterministic offline tests unless explicitly mocked
    monkeypatch.setattr(settings, "gemini_api_key", "")
    monkeypatch.setattr(settings, "llm_provider", "disabled")

    with TestClient(app) as tc:
        yield tc


def _ingest_two_synthetic_fixtures(tc: TestClient) -> None:
    tc.post(
        "/api/corpus/ingest-text",
        json={
            "document_name": "synthetic_region_a.txt",
            "framework_id": "fw-privacy-a",
            "jurisdiction_id": "EU",
            "source_citation": "Synthetic Fixture EU-A (Test Only)",
            "content": (
                "Article 9 - Biometric Prohibition\n"
                "Processing of raw facial biometric vectors for unique identification shall be prohibited "
                "absent explicit consent and regional enclave storage.\n\n"
                "Article 17 - Right to Erasure\n"
                "Data subjects have the right to immediate erasure and cryptographic key destruction upon request."
            ),
        },
    )
    tc.post(
        "/api/corpus/ingest-text",
        json={
            "document_name": "synthetic_region_b.txt",
            "framework_id": "fw-audit-b",
            "jurisdiction_id": "US",
            "source_citation": "Synthetic Fixture US-B (Test Only)",
            "content": (
                "Section 402 - Centralized Fraud Audit Retention\n"
                "Financial fraud telemetry logs shall retain dispute audit records for 365 days.\n\n"
                "Section 408 - Human Oversight Review\n"
                "Automated SSO access denials require human oversight review and opt-out fallback."
            ),
        },
    )


def test_empty_corpus_orchestration_labels_illustrative(client: TestClient) -> None:
    resp = client.post(
        "/api/analyze",
        json={
            "feature_name": "Biometric SSO Telemetry",
            "feature_description": "Streams facial liveness vectors to US-East for 365 days.",
            "jurisdictions": ["EU", "US"],
            "frameworks": ["fw-privacy-a", "fw-audit-b"],
        },
    )
    assert resp.status_code == 200
    data = resp.json()

    assert data["illustrative_only"] is True
    assert data["legal_disclaimer"] == MANDATORY_LEGAL_DISCLAIMER
    assert data["evidence_chain"]["corpus_available"] is False
    assert data["evidence_chain"]["verification_status"] == "illustrative_unverified"
    assert data["evidence_chain"]["verified_citations_count"] == 0
    assert data["regulatory_mapping"]["evidence_sufficient"] is False
    assert data["regulatory_mapping"]["mappings"] == []
    assert data["conflict_matrix"]["evidence_sufficient"] is False
    assert data["conflict_matrix"]["conflicts"] == []
    assert data["compliance_architecture"]["evidence_sufficient"] is False
    assert data["policy_specification"]["illustrative_only"] is True
    assert data["policy_specification"]["mandatory_count"] == 0

    # Empty-corpus amendment simulation also stays explicitly illustrative
    sim_resp = client.post(
        "/api/simulate-amendment",
        json={
            "matter_id": data["matter_id"],
            "amendment_clause": "Hypothetical clause banning cloud biometric storage.",
        },
    )
    assert sim_resp.status_code == 200
    sim = sim_resp.json()
    assert sim["illustrative_only"] is True
    assert sim["evidence_sufficient"] is False
    assert sim["impact_level"] == "Undetermined"
    assert sim["legal_disclaimer"] == MANDATORY_LEGAL_DISCLAIMER


def test_missing_evidence_reports_insufficient_statutory_evidence(client: TestClient) -> None:
    client.post(
        "/api/corpus/ingest-text",
        json={
            "document_name": "maritime_fixture.txt",
            "framework_id": "fw-maritime",
            "jurisdiction_id": "GLOBAL",
            "source_citation": "Synthetic Maritime Fixture",
            "content": (
                "Section 1 - Vessel Hull Inspection\n"
                "Cargo vessels exceeding five hundred tons shall inspect hull ballast valves quarterly."
            ),
        },
    )

    resp = client.post(
        "/api/analyze",
        json={
            "feature_name": "Biometric Authentication Telemetry",
            "feature_description": "Facial liveness scoring for enterprise SSO login retained for 365 days.",
            "jurisdictions": ["EU"],
            "frameworks": ["fw-privacy-a"],
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["illustrative_only"] is False
    assert data["evidence_chain"]["corpus_available"] is True
    assert data["evidence_chain"]["verification_status"] == "insufficient_evidence"
    assert data["regulatory_mapping"]["evidence_sufficient"] is False
    assert "Insufficient statutory evidence" in data["regulatory_mapping"]["message"]
    assert data["conflict_matrix"]["evidence_sufficient"] is False
    assert data["conflict_matrix"]["conflicts"] == []


def test_full_six_agent_orchestration_and_dashboard_persistence(client: TestClient) -> None:
    _ingest_two_synthetic_fixtures(client)

    resp = client.post(
        "/api/analyze",
        json={
            "feature_name": "Global Biometric Fraud Telemetry v2.4",
            "feature_description": (
                "Real-time facial biometric liveness scoring during enterprise SSO authentication. "
                "Vectors are streamed cross-border to a centralized audit cluster and retained for 365 days "
                "with automated lockout decisions."
            ),
            "jurisdictions": ["EU", "US"],
            "frameworks": ["fw-privacy-a", "fw-audit-b"],
        },
    )
    assert resp.status_code == 200
    bundle = resp.json()

    # 1. Intake
    intake = bundle["intake"]
    assert "biometric_data" in intake["data_types"]
    assert intake["cross_border_transfer"] is True
    assert intake["automated_decisioning"] is True
    assert intake["retention_days"] == 365

    # 2. Regulatory Mapping
    mapping = bundle["regulatory_mapping"]
    assert mapping["corpus_available"] is True
    assert mapping["evidence_sufficient"] is True
    assert len(mapping["mappings"]) >= 2
    retrieved_ids = {m["section_id"] for m in mapping["mappings"]}

    # 3. Conflict Matrix Structure & Grounding
    cmatrix = bundle["conflict_matrix"]
    assert cmatrix["evidence_sufficient"] is True
    assert len(cmatrix["conflicts"]) >= 1
    for cnf in cmatrix["conflicts"]:
        assert cnf["conflict_type"] in {"direct_conflict", "conditional_overlap", "compatible_obligation"}
        assert cnf["severity"] in {"critical", "conditional", "low"}
        assert len(cnf["evidence_section_ids"]) >= 1
        assert set(cnf["evidence_section_ids"]).issubset(retrieved_ids)

    # 4. Architecture & Mandatory Rights Preservation
    arch = bundle["compliance_architecture"]
    assert arch["evidence_sufficient"] is True
    assert len(arch["controls"]) >= 3
    assert len(arch["mandatory_rights_preserved"]) >= 1
    assert any(ctrl["layer"] == "rights_enforcement" for ctrl in arch["controls"])
    for ctrl in arch["controls"]:
        assert ctrl["preserves_mandatory_rights"] is True
        assert set(ctrl["supporting_section_ids"]).issubset(retrieved_ids)

    # 5. Policy Specification Separation (mandatory vs recommendation)
    pol = bundle["policy_specification"]
    assert pol["illustrative_only"] is False
    assert pol["mandatory_count"] >= 1
    assert pol["recommendation_count"] >= 1
    mandatory_reqs = [r for r in pol["requirements"] if r["obligation_level"] == "mandatory"]
    recommendation_reqs = [r for r in pol["requirements"] if r["obligation_level"] == "recommendation"]
    assert len(mandatory_reqs) == pol["mandatory_count"]
    assert len(recommendation_reqs) == pol["recommendation_count"]
    for req in mandatory_reqs:
        assert len(req["evidence_section_ids"]) >= 1
        assert set(req["evidence_section_ids"]).issubset(retrieved_ids)

    # Traceable Evidence Chain
    chain = bundle["evidence_chain"]
    assert chain["verification_status"] == "corpus_checked"
    assert chain["verified_citations_count"] == len(mapping["mappings"])
    assert chain["rejected_citations_count"] == 0
    assert bundle["legal_disclaimer"] == MANDATORY_LEGAL_DISCLAIMER

    # Persistence endpoints: GET /api/matters, GET /api/matters/{id}, GET /api/dashboard
    matters_resp = client.get("/api/matters")
    assert matters_resp.status_code == 200
    mdata = matters_resp.json()
    assert mdata["total"] == 1
    assert mdata["matters"][0]["matter_id"] == bundle["matter_id"]

    detail_resp = client.get(f"/api/matters/{bundle['matter_id']}")
    assert detail_resp.status_code == 200
    assert detail_resp.json()["matter_id"] == bundle["matter_id"]

    dash_resp = client.get("/api/dashboard")
    assert dash_resp.status_code == 200
    ddata = dash_resp.json()
    assert ddata["total_analyses"] == 1
    assert ddata["corpus_verification_available"] is True
    assert ddata["verified_citations_count"] == chain["verified_citations_count"]
    assert ddata["illustrative_only"] is False

    # 6. Amendment Impact Re-evaluation
    sim_resp = client.post(
        "/api/simulate-amendment",
        json={
            "matter_id": bundle["matter_id"],
            "amendment_clause": (
                "Hypothetical amendment prohibiting cloud-side facial biometric inference and requiring "
                "immediate regional key destruction for erasure."
            ),
            "target_jurisdiction": "EU",
        },
    )
    assert sim_resp.status_code == 200
    report = sim_resp.json()
    assert report["matter_id"] == bundle["matter_id"]
    assert report["illustrative_only"] is False
    assert report["evidence_sufficient"] is True
    assert report["impact_level"] in {"High", "Medium", "Low"}
    assert len(report["affected_section_ids"]) >= 1
    assert any(r["impact_status"] == "modified" for r in report["affected_requirements"])
    assert report["updated_conflicts"]["evidence_sufficient"] is True
    assert report["updated_architecture"]["evidence_sufficient"] is True
    assert report["evidence_chain"]["verified_citations_count"] >= 1
    assert report["legal_disclaimer"] == MANDATORY_LEGAL_DISCLAIMER


def test_unsupported_llm_citations_are_rejected_and_errors_handled(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _ingest_two_synthetic_fixtures(client)

    # Simulate Gemini returning a hallucinated section_id in ConflictAgent / MappingAgent
    def fake_try_generate(prompt, schema):  # noqa: ARG001
        name = schema.__name__
        if name == "_LLMConflictList":
            return (
                schema.model_validate(
                    {
                        "conflicts": [
                            {
                                "conflict_type": "direct_conflict",
                                "severity": "critical",
                                "title": "Hallucinated Conflict",
                                "left_section_id": "doc-fake::sec-9999",
                                "right_section_id": "doc-fake::sec-8888",
                                "explanation": "Invented conflict",
                                "proposed_resolution": "Invented fix",
                            }
                        ]
                    }
                ),
                "gemini",
                "Mocked Gemini with hallucinated IDs",
            )
        return None, "deterministic_fallback", "Fallback"

    monkeypatch.setattr(gemini_client, "try_generate_structured", fake_try_generate)

    resp = client.post(
        "/api/analyze",
        json={
            "feature_name": "Biometric Audit Feature",
            "feature_description": "Biometric facial identification with 365 day fraud audit retention.",
            "jurisdictions": ["EU", "US"],
            "frameworks": ["fw-privacy-a", "fw-audit-b"],
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    # Hallucinated section IDs must NEVER appear in conflict_matrix
    for cnf in data["conflict_matrix"]["conflicts"]:
        assert "doc-fake::sec-9999" not in cnf["evidence_section_ids"]
        assert "doc-fake::sec-8888" not in cnf["evidence_section_ids"]

    # Missing matter 404 handling
    missing_sim = client.post(
        "/api/simulate-amendment",
        json={
            "matter_id": "LF-DOES-NOT-EXIST",
            "amendment_clause": "Hypothetical amendment clause text of sufficient length.",
        },
    )
    assert missing_sim.status_code == 404

    # Intake validation error handling (whitespace-only feature name)
    bad_intake = client.post(
        "/api/analyze",
        json={
            "feature_name": "   ",
            "feature_description": "Valid description of at least ten characters.",
            "jurisdictions": ["EU"],
            "frameworks": ["fw-privacy-a"],
        },
    )
    assert bad_intake.status_code == 422
