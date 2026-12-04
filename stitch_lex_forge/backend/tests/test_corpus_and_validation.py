"""Automated tests for statutory ingestion, BM25 retrieval, citation validation, and empty corpus handling."""

from __future__ import annotations

from pathlib import Path
from typing import List

import pytest
from fastapi.testclient import TestClient

from backend.config import settings
from backend.main import app
from backend.retrieval.retriever import retriever


def _build_minimal_pdf(pages_text: List[str]) -> bytes:
    """Construct a valid multi-page PDF 1.4 document in pure Python for testing pypdf ingestion."""
    objects: List[bytes] = []

    # 1: Catalog, 2: Pages
    page_obj_nums = [3 + idx * 2 for idx in range(len(pages_text))]
    kids_refs = " ".join(f"{num} 0 R" for num in page_obj_nums)

    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(
        f"2 0 obj\n<< /Type /Pages /Kids [{kids_refs}] /Count {len(pages_text)} >>\nendobj\n".encode(
            "latin-1"
        )
    )

    font_obj_num = 3 + len(pages_text) * 2
    for idx, text in enumerate(pages_text):
        page_num = 3 + idx * 2
        content_num = page_num + 1

        escaped_lines = []
        y = 740
        for line in text.splitlines():
            safe = (
                line.replace("\\", "\\\\")
                .replace("(", "\\(")
                .replace(")", "\\)")
            )
            escaped_lines.append(f"BT /F1 11 Tf 50 {y} Td ({safe}) Tj ET")
            y -= 16
        stream_data = "\n".join(escaped_lines).encode("latin-1")

        objects.append(
            f"{page_num} 0 obj\n"
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_obj_num} 0 R >> >> "
            f"/Contents {content_num} 0 R >>\nendobj\n".encode("latin-1")
        )
        objects.append(
            f"{content_num} 0 obj\n<< /Length {len(stream_data)} >>\nstream\n".encode("latin-1")
            + stream_data
            + b"\nendstream\nendobj\n"
        )

    objects.append(
        f"{font_obj_num} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n".encode(
            "latin-1"
        )
    )

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "latin-1"
        )
    )
    return bytes(pdf)


@pytest.fixture()
def isolated_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Provide a TestClient backed by isolated temporary SQLite DB and corpus directory."""
    db_file = tmp_path / "test_lexforge.db"
    corpus_dir = tmp_path / "corpus"
    corpus_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "db_path", db_file)
    monkeypatch.setattr(settings, "corpus_dir", corpus_dir)
    monkeypatch.setattr(retriever, "db_path", db_file)
    monkeypatch.setattr(retriever, "corpus_dir", corpus_dir)

    with TestClient(app) as client:
        yield client


def test_empty_corpus_handling(isolated_client: TestClient) -> None:
    status_resp = isolated_client.get("/api/corpus/status")
    assert status_resp.status_code == 200
    status_data = status_resp.json()
    assert status_data["status"] == "empty"
    assert status_data["documents_count"] == 0
    assert status_data["verification_available"] is False
    assert "Insufficient statutory evidence" in status_data["message"]

    search_resp = isolated_client.post(
        "/api/corpus/search",
        json={"query": "biometric vector localization", "top_k": 5},
    )
    assert search_resp.status_code == 200
    search_data = search_resp.json()
    assert search_data["corpus_available"] is False
    assert search_data["total_results"] == 0
    assert "Insufficient statutory evidence" in search_data["message"]

    verify_resp = isolated_client.post(
        "/api/citations/verify",
        json={
            "claims": [
                {
                    "claim_id": "CLM-EMPTY-1",
                    "quoted_text": "Synthetic sample quote that cannot be verified without a corpus.",
                }
            ]
        },
    )
    assert verify_resp.status_code == 200
    verify_data = verify_resp.json()
    assert verify_data["corpus_available"] is False
    assert verify_data["verification_enabled"] is False
    assert "Insufficient statutory evidence" in verify_data["message"]
    assert verify_data["results"][0]["verified"] is False
    assert verify_data["results"][0]["status"] == "corpus_unavailable"


def test_text_ingestion_preserves_wording_and_stable_ids(isolated_client: TestClient) -> None:
    synthetic_text = (
        "Section 101 - Biometric Vector Storage\n"
        "Raw facial biometric vectors shall be retained exclusively inside the local regional vault.\n\n"
        "Article 204(a) - Audit Trail Retention\n"
        "Cryptographic risk scores shall be logged for 365 days without raw biometric templates."
    )

    payload = {
        "document_name": "synthetic_test_code.txt",
        "content": synthetic_text,
        "framework_id": "test-fw-alpha",
        "jurisdiction_id": "test-jur-a",
        "source_citation": "Synthetic Test Charter (Test Fixture Only)",
    }

    resp1 = isolated_client.post("/api/corpus/ingest-text", json=payload)
    assert resp1.status_code == 200
    data1 = resp1.json()
    assert data1["sections_extracted"] == 2
    assert data1["document"]["document_name"] == "synthetic_test_code.txt"
    assert data1["document"]["framework_id"] == "test-fw-alpha"
    assert data1["document"]["jurisdiction_id"] == "test-jur-a"
    assert data1["sections"][0]["section_number"] == "Section 101"
    assert (
        "Raw facial biometric vectors shall be retained exclusively inside the local regional vault."
        in data1["sections"][0]["exact_text"]
    )
    assert data1["sections"][1]["section_number"] == "Article 204(a)"
    assert data1["corpus_status"]["verification_available"] is True

    # Idempotent re-ingestion produces identical stable document_id and section_ids
    resp2 = isolated_client.post("/api/corpus/ingest-text", json=payload)
    assert resp2.status_code == 200
    data2 = resp2.json()
    assert data2["document"]["document_id"] == data1["document"]["document_id"]
    assert [s["section_id"] for s in data2["sections"]] == [
        s["section_id"] for s in data1["sections"]
    ]


def test_pdf_ingestion_and_page_references(isolated_client: TestClient) -> None:
    pdf_bytes = _build_minimal_pdf(
        [
            "Article 12 - Regional Inference\nBiometric matching inference shall execute locally within the enclave.",
            "Article 19 - Export Prohibition\nCross-border export of raw biometric templates shall be prohibited.",
        ]
    )

    resp = isolated_client.post(
        "/api/corpus/ingest",
        files={"file": ("synthetic_statute.pdf", pdf_bytes, "application/pdf")},
        data={
            "framework_id": "test-fw-pdf",
            "jurisdiction_id": "test-jur-eu",
            "source_citation": "Synthetic PDF Statute Fixture",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["document"]["file_type"] == "pdf"
    assert body["document"]["page_count"] == 2
    assert body["sections_extracted"] == 2
    assert body["sections"][0]["page_number"] == 1
    assert body["sections"][0]["section_number"] == "Article 12"
    assert body["sections"][1]["page_number"] == 2
    assert body["sections"][1]["section_number"] == "Article 19"
    assert "Cross-border export of raw biometric templates shall be prohibited." in body["sections"][1]["exact_text"]


def test_bm25_search_and_citation_validation_cases(isolated_client: TestClient) -> None:
    # Ingest two documents across different jurisdictions
    doc_a = isolated_client.post(
        "/api/corpus/ingest-text",
        json={
            "document_name": "fixture_a.txt",
            "framework_id": "fw-a",
            "jurisdiction_id": "jur-a",
            "source_citation": "Synthetic Fixture A",
            "content": (
                "Section 10 - Biometric Export Ban\n"
                "Cross-border export of raw biometric identifiers shall be prohibited absent explicit consent.\n\n"
                "Section 11 - Key Destruction\n"
                "Regional encryption keys shall be destroyed within 24 hours of an erasure request."
            ),
        },
    ).json()

    pdf_bytes = _build_minimal_pdf(
        [
            "Article 40 - Security Assessment\nSensitive telemetry transfers require prior security assessment by the regional board."
        ]
    )
    isolated_client.post(
        "/api/corpus/ingest",
        files={"file": ("fixture_b.pdf", pdf_bytes, "application/pdf")},
        data={
            "framework_id": "fw-b",
            "jurisdiction_id": "jur-b",
            "source_citation": "Synthetic Fixture B",
        },
    )

    # 1. BM25 Search returns exact quotation, document name, section ID, and metadata
    search_resp = isolated_client.post(
        "/api/corpus/search",
        json={
            "query": "raw biometric identifiers prohibited explicit consent",
            "top_k": 3,
            "jurisdictions": ["jur-a"],
        },
    )
    assert search_resp.status_code == 200
    search_data = search_resp.json()
    assert search_data["corpus_available"] is True
    assert search_data["total_results"] >= 1
    top_hit = search_data["results"][0]
    assert top_hit["document_name"] == "fixture_a.txt"
    assert top_hit["section_number"] == "Section 10"
    assert "shall be prohibited absent explicit consent." in top_hit["exact_quotation"]

    target_section_id = doc_a["sections"][0]["section_id"]

    # 2. Exact quotation matching -> verified=True
    # 3. Incorrect / altered quotation ("prohibited" -> "permitted") -> rejected
    # 4. Missing section ID -> rejected without guessing
    # 5. Completely fabricated quotation -> rejected
    verify_resp = isolated_client.post(
        "/api/citations/verify",
        json={
            "claims": [
                {
                    "claim_id": "CLM-EXACT",
                    "section_id": target_section_id,
                    "quoted_text": "Cross-border export of raw biometric identifiers shall be prohibited absent explicit consent.",
                },
                {
                    "claim_id": "CLM-ALTERED",
                    "section_id": target_section_id,
                    "quoted_text": "Cross-border export of raw biometric identifiers shall be permitted absent explicit consent.",
                },
                {
                    "claim_id": "CLM-MISSING-SEC",
                    "section_id": "doc-nonexistent::sec-9999",
                    "quoted_text": "Cross-border export of raw biometric identifiers shall be prohibited absent explicit consent.",
                },
                {
                    "claim_id": "CLM-UNSUPPORTED",
                    "quoted_text": "All biometric templates must be uploaded to a public blockchain within 12 hours.",
                },
            ]
        },
    )
    assert verify_resp.status_code == 200
    vdata = verify_resp.json()
    assert vdata["corpus_available"] is True
    assert vdata["verification_enabled"] is True
    assert vdata["verified_count"] == 1
    assert vdata["rejected_count"] == 3

    by_id = {r["claim_id"]: r for r in vdata["results"]}
    assert by_id["CLM-EXACT"]["verified"] is True
    assert by_id["CLM-EXACT"]["status"] == "verified"
    assert by_id["CLM-EXACT"]["document_name"] == "fixture_a.txt"
    assert by_id["CLM-EXACT"]["section_number"] == "Section 10"

    assert by_id["CLM-ALTERED"]["verified"] is False
    assert by_id["CLM-ALTERED"]["status"] == "rejected"

    assert by_id["CLM-MISSING-SEC"]["verified"] is False
    assert by_id["CLM-MISSING-SEC"]["status"] == "rejected"
    assert "does not exist" in by_id["CLM-MISSING-SEC"]["reason"]

    assert by_id["CLM-UNSUPPORTED"]["verified"] is False
    assert by_id["CLM-UNSUPPORTED"]["status"] == "rejected"
