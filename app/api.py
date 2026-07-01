import json
import logging
import os
from collections.abc import Iterator
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from starlette.requests import Request
from starlette.responses import JSONResponse, StreamingResponse

from app.config import build_run_config
from app.rag import runbooks as kb
from app.rag.runbooks import RunbookError
from app.research.runner import (
    build_research_result,
    run_research,
    stream_research_events,
)
from app.runner import build_triage_result, run_triage, stream_triage_events
from app.state import IncidentState

logger = logging.getLogger(__name__)

app = FastAPI(title="CloudOps Runbook Copilot")

Environment = Literal["dev", "qa", "stage", "prod", "unknown"]

_origins = os.getenv("ALLOWED_ORIGINS", "*")
_allow_origins = ["*"] if _origins == "*" else [o.strip() for o in _origins.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TriageRequest(BaseModel):
    incident_text: str = Field(min_length=10, max_length=8000)
    service_hint: str | None = Field(default=None, max_length=200)
    environment: Environment = "unknown"


class Source(BaseModel):
    title: str
    source: str
    source_type: str = "curated_runbook"


class TriageResponse(BaseModel):
    incident_type: str | None
    severity: str | None
    risk_level: str | None
    human_approval_required: bool
    service_hint: str | None
    service_resolved: bool | None
    resolved_service: str | None
    selected_tools: list[str]
    final_response: str
    sources: list[Source]
    kb_coverage: float = 0.0
    kb_coverage_weak: bool = False
    used_research_notes: bool = False
    note_sources: list[Source] = []
    suggested_research_question: str = ""
    input_rejected: bool = False


def _sse(event: str, data: str) -> str:
    return f"event: {event}\ndata: {data}\n\n"


def _build_state(request: TriageRequest) -> IncidentState:
    state: IncidentState = {
        "incident_text": request.incident_text,
        "environment": request.environment,
    }
    if request.service_hint:
        state["service_hint"] = request.service_hint
    return state


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/triage", response_model=TriageResponse)
def triage(request: TriageRequest) -> TriageResponse:
    state = _build_state(request)
    config = build_run_config(request.environment, request.service_hint)
    try:
        result = run_triage(state, config=config)
    except Exception:
        logger.exception("Triage failed")
        raise HTTPException(status_code=500, detail="Triage failed") from None
    return TriageResponse(**build_triage_result(result))


def _stream_triage_sse(request: TriageRequest) -> Iterator[str]:
    state = _build_state(request)
    config = build_run_config(request.environment, request.service_hint)
    try:
        for kind, data in stream_triage_events(state, config):
            if kind == "token":
                yield _sse("token", json.dumps(data))
            elif kind == "final":
                yield _sse("done", json.dumps(build_triage_result(data)))
    except Exception:
        logger.exception("Triage stream failed")
        yield _sse("error", json.dumps("Triage failed. Check server logs."))


@app.post("/triage/stream")
def triage_stream(request: TriageRequest) -> StreamingResponse:
    return StreamingResponse(
        _stream_triage_sse(request),
        media_type="text/event-stream",
    )


# --- Deep research ------------------------------------------------------------


class ResearchRequest(BaseModel):
    question: str = Field(min_length=10, max_length=2000)
    incident_context: str | None = Field(default=None, max_length=8000)


class ResearchSource(BaseModel):
    title: str
    url: str


class ResearchResponse(BaseModel):
    question: str
    report: str
    sources: list[ResearchSource]
    iterations: int
    sub_queries: list[str]
    input_rejected: bool = False


@app.post("/research", response_model=ResearchResponse)
def research(request: ResearchRequest) -> ResearchResponse:
    config = build_run_config("research", None, mode="deep-research")
    try:
        result = run_research(request.question, request.incident_context, config=config)
    except Exception:
        logger.exception("Research failed")
        raise HTTPException(status_code=500, detail="Research failed") from None
    return ResearchResponse(**build_research_result(result))


def _stream_research_sse(request: ResearchRequest) -> Iterator[str]:
    config = build_run_config("research", None, mode="deep-research")
    try:
        for kind, data in stream_research_events(
            request.question, request.incident_context, config=config
        ):
            if kind == "trace":
                yield _sse("trace", json.dumps(data))
            elif kind == "token":
                yield _sse("token", json.dumps(data))
            elif kind == "final":
                yield _sse("done", json.dumps(build_research_result(data)))
    except Exception:
        logger.exception("Research stream failed")
        yield _sse("error", json.dumps("Research failed. Check server logs."))


@app.post("/research/stream")
def research_stream(request: ResearchRequest) -> StreamingResponse:
    return StreamingResponse(
        _stream_research_sse(request),
        media_type="text/event-stream",
    )


# --- Knowledge base: trusted runbooks + research notes ------------------------


class RunbookMeta(BaseModel):
    slug: str
    title: str
    origin: str
    source_type: str
    bytes: int
    modified_at: str
    generated_by: str | None = None
    created_at: str | None = None
    origin_urls: str | None = None
    question: str | None = None
    status: str | None = None


class CreateRunbookRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=1_000_000)


class SaveNoteRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=1_000_000)
    origin_urls: list[str] = []
    generated_by: str | None = None
    question: str | None = None


class PromoteRequest(BaseModel):
    slug: str = Field(min_length=1, max_length=200)
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=1_000_000)


@app.get("/runbooks", response_model=list[RunbookMeta])
def list_runbooks() -> list[dict]:
    return kb.list_runbooks()


@app.post("/runbooks", response_model=RunbookMeta)
def create_runbook(request: CreateRunbookRequest) -> dict:
    return kb.save_runbook(request.title, request.content)


@app.post("/runbooks/upload", response_model=RunbookMeta)
async def upload_runbook(
    file: UploadFile = File(...),
    title: str | None = Form(default=None),
) -> dict:
    raw = await file.read()
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400, detail="File must be UTF-8 text."
        ) from exc
    effective_title = title or (file.filename or "untitled").rsplit(".", 1)[0]
    return kb.save_runbook(effective_title, content, filename=file.filename)


@app.post("/runbooks/promote", response_model=RunbookMeta)
def promote_runbook(request: PromoteRequest) -> dict:
    return kb.promote_note(request.slug, request.title, request.content)


@app.delete("/runbooks/{slug}")
def delete_runbook(slug: str) -> dict[str, str]:
    kb.delete_runbook(slug)
    return {"status": "deleted", "slug": slug}


@app.get("/research/notes", response_model=list[RunbookMeta])
def list_research_notes() -> list[dict]:
    return kb.list_research_notes()


@app.post("/research/notes", response_model=RunbookMeta)
def save_research_note(request: SaveNoteRequest) -> dict:
    return kb.save_research_note(
        request.title,
        request.content,
        origin_urls=request.origin_urls,
        generated_by=request.generated_by,
        question=request.question,
    )


@app.get("/research/notes/{slug}")
def get_research_note(slug: str) -> dict:
    return kb.get_research_note(slug)


@app.delete("/research/notes/{slug}")
def delete_research_note(slug: str) -> dict[str, str]:
    kb.delete_research_note(slug)
    return {"status": "deleted", "slug": slug}


@app.exception_handler(RunbookError)
async def _runbook_error_handler(_: Request, exc: RunbookError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})
