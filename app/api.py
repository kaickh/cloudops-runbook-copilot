import json
import os
from collections.abc import Iterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from starlette.responses import StreamingResponse

from app.config import build_run_config
from app.runner import build_triage_result, run_triage, stream_triage_events
from app.state import IncidentState

app = FastAPI(title="CloudOps Runbook Copilot")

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
    incident_text: str
    service_hint: str | None = None
    environment: str = "unknown"


class Source(BaseModel):
    title: str
    source: str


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
    result = run_triage(state, config=config)
    return TriageResponse(**build_triage_result(result))


def _stream_triage_sse(request: TriageRequest) -> Iterator[str]:
    state = _build_state(request)
    config = build_run_config(request.environment, request.service_hint)
    for kind, data in stream_triage_events(state, config):
        if kind == "token":
            yield _sse("token", json.dumps(data))
        elif kind == "final":
            yield _sse("done", json.dumps(build_triage_result(data)))


@app.post("/triage/stream")
def triage_stream(request: TriageRequest) -> StreamingResponse:
    return StreamingResponse(
        _stream_triage_sse(request),
        media_type="text/event-stream",
    )
