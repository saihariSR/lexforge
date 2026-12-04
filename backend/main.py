"""FastAPI application entrypoint for LexForge backend."""

from __future__ import annotations

import platform
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .agents.intake_agent import IntakeValidationError
from .config import settings
from .llm.gemini_client import gemini_client
from .orchestrator import MatterNotFoundError, orchestrator
from .retrieval.ingestion import IngestionError
from .retrieval.retriever import retriever
from .schemas import (
    AmendmentImpactReport,
    AmendmentSimulationRequest,
    AnalysisBundleResponse,
    AnalysisRequest,
    CitationVerifyRequest,
    CitationVerifyResponse,
    CorpusSearchRequest,
    CorpusSearchResponse,
    CorpusSearchResult,
    CorpusStatusDetail,
    DashboardResponse,
    ErrorResponse,
    HealthResponse,
    IngestResponse,
    LLMStatus,
    MattersListResponse,
    TextIngestRequest,
)
from .storage import check_db_health, init_db
from .validation.citation_validator import citation_validator


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize SQLite storage and scan statutory corpus on startup."""
    init_db()
    retriever.load()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Backend API for LexForge — Cross-Jurisdictional Regulatory Conflict Resolver. "
        "Does not claim legal citation verification unless authentic statutory documents are loaded."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException) -> JSONResponse:
    payload = ErrorResponse(
        error=str(exc.detail),
        code=f"HTTP_{exc.status_code}",
        detail=exc.detail,
    )
    return JSONResponse(status_code=exc.status_code, content=payload.model_dump())


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    payload = ErrorResponse(
        error="Request validation failed.",
        code="VALIDATION_ERROR",
        detail=exc.errors(),
    )
    return JSONResponse(status_code=422, content=payload.model_dump())


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    payload = ErrorResponse(
        error="An unexpected internal server error occurred.",
        code="INTERNAL_SERVER_ERROR",
        detail=str(exc),
    )
    return JSONResponse(status_code=500, content=payload.model_dump())



@app.get(
    "/api/health",
    response_model=HealthResponse,
    summary="Backend health, SQLite status, corpus status, and LLM readiness",
)
async def health_check() -> HealthResponse:
    """Return service health without fabricating corpus or verification claims."""
    db_status = check_db_health()
    corpus_status = retriever.load()
    overall_status = (
        "ok" if db_status.status == "ok" and corpus_status.status != "error" else "degraded"
    )

    provider = settings.llm_provider
    model = (
        settings.ollama_model
        if provider == "ollama"
        else settings.gemini_model
        if provider == "gemini"
        else "unknown"
    )

    return HealthResponse(
        status=overall_status,
        service="lexforge-backend",
        version=settings.app_version,
        python_version=platform.python_version(),
        database=db_status,
        corpus=corpus_status,
        llm=LLMStatus(
            provider=provider,
            configured=gemini_client.is_ready(),
            model=model,
        ),
    )


@app.get(
    "/api/corpus/status",
    response_model=CorpusStatusDetail,
    summary="Inspect loaded statutory corpus documents and verification readiness",
)
async def get_corpus_status() -> CorpusStatusDetail:
    status = retriever.load()
    return CorpusStatusDetail(
        **status.model_dump(),
        documents=retriever.get_document_summaries(),
    )


@app.post(
    "/api/corpus/ingest",
    response_model=IngestResponse,
    summary="Ingest a statutory PDF, text, markdown, or JSON document into the corpus",
)
async def ingest_corpus_file(
    file: UploadFile = File(...),
    framework_id: str = Form("unspecified"),
    jurisdiction_id: str = Form("unspecified"),
    source_citation: Optional[str] = Form(None),
) -> IngestResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Uploaded file must have a filename.")
    raw_bytes = await file.read()
    try:
        document, sections, corpus_status = retriever.ingest_upload(
            filename=file.filename,
            raw_bytes=raw_bytes,
            framework_id=framework_id,
            jurisdiction_id=jurisdiction_id,
            source_citation=source_citation,
        )
    except IngestionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return IngestResponse(
        document=document,
        sections_extracted=len(sections),
        sections=sections,
        corpus_status=corpus_status,
    )


@app.post(
    "/api/corpus/ingest-text",
    response_model=IngestResponse,
    summary="Ingest raw statutory text with document metadata",
)
async def ingest_corpus_text(payload: TextIngestRequest) -> IngestResponse:
    try:
        document, sections, corpus_status = retriever.ingest_text_payload(
            document_name=payload.document_name,
            content=payload.content,
            framework_id=payload.framework_id,
            jurisdiction_id=payload.jurisdiction_id,
            source_citation=payload.source_citation,
        )
    except IngestionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return IngestResponse(
        document=document,
        sections_extracted=len(sections),
        sections=sections,
        corpus_status=corpus_status,
    )


@app.post(
    "/api/corpus/search",
    response_model=CorpusSearchResponse,
    summary="Search loaded statutory sections using BM25 retrieval",
)
async def search_corpus(payload: CorpusSearchRequest) -> CorpusSearchResponse:
    status = retriever.get_corpus_status()
    if not status.verification_available:
        return CorpusSearchResponse(
            query=payload.query,
            corpus_available=False,
            total_results=0,
            message="Insufficient statutory evidence: no authentic statutory documents are loaded.",
            results=[],
        )

    matches = retriever.search(
        query=payload.query,
        top_k=payload.top_k,
        jurisdictions=payload.jurisdictions,
        frameworks=payload.frameworks,
        document_id=payload.document_id,
    )
    results = [CorpusSearchResult(**item) for item in matches]
    msg = (
        f"Found {len(results)} matching statutory section(s)."
        if results
        else "No matching statutory sections found in loaded corpus."
    )
    return CorpusSearchResponse(
        query=payload.query,
        corpus_available=True,
        total_results=len(results),
        message=msg,
        results=results,
    )


@app.post(
    "/api/citations/verify",
    response_model=CitationVerifyResponse,
    summary="Verify quoted statutory citations strictly against stored source text",
)
async def verify_citations(payload: CitationVerifyRequest) -> CitationVerifyResponse:
    return citation_validator.verify_batch(payload.claims)


@app.post(
    "/api/analyze",
    response_model=AnalysisBundleResponse,
    summary="Run all specialized compliance-engineering agents and persist matter bundle",
)
async def analyze_feature(payload: AnalysisRequest) -> AnalysisBundleResponse:
    try:
        return orchestrator.run_analysis(payload)
    except IntakeValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get(
    "/api/matters",
    response_model=MattersListResponse,
    summary="List persisted compliance analysis matters",
)
async def list_matters() -> MattersListResponse:
    return orchestrator.list_matters()


@app.get(
    "/api/matters/{matter_id}",
    response_model=AnalysisBundleResponse,
    summary="Retrieve full stored analysis bundle for a specific matter",
)
async def get_matter_detail(matter_id: str) -> AnalysisBundleResponse:
    try:
        return orchestrator.get_matter(matter_id)
    except MatterNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get(
    "/api/dashboard",
    response_model=DashboardResponse,
    summary="Aggregated dashboard KPIs, corpus readiness, and recent matters",
)
async def get_dashboard() -> DashboardResponse:
    return orchestrator.get_dashboard()


@app.post(
    "/api/simulate-amendment",
    response_model=AmendmentImpactReport,
    summary="Re-run retrieval, conflict analysis, and architecture evaluation for a simulated amendment",
)
async def simulate_amendment(payload: AmendmentSimulationRequest) -> AmendmentImpactReport:
    try:
        return orchestrator.simulate_amendment(payload)
    except MatterNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.main:app", host=settings.host, port=settings.port, reload=True)
