from collections.abc import Iterator
from typing import Any

from langchain_core.messages import BaseMessageChunk

from app.graph import build_graph
from app.state import IncidentState

RESPONDER_NODES = {
    "generate_standard_response",
    "generate_escalation_safe_response",
}


def run_triage(
    state: IncidentState,
    config: dict | None = None,
) -> dict:
    return build_graph().invoke(state, config=config)


def stream_triage_events(
    state: IncidentState,
    config: dict | None = None,
) -> Iterator[tuple[str, Any]]:
    graph = build_graph()
    final_state: dict | None = None

    for mode, payload in graph.stream(
        state,
        config=config,
        stream_mode=["messages", "values"],
    ):
        if mode == "messages":
            message_chunk, metadata = payload
            node = metadata.get("langgraph_node")
            if node in RESPONDER_NODES and isinstance(message_chunk, BaseMessageChunk):
                content = message_chunk.content
                if isinstance(content, str) and content:
                    yield ("token", content)
        elif mode == "values":
            final_state = payload

    if final_state is not None:
        yield ("final", final_state)


def _dedupe_sources(docs: list[dict]) -> list[dict[str, str]]:
    sources: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for doc in docs:
        title = doc.get("title", "")
        source = doc.get("source", "")
        key = (title, source)
        if key not in seen:
            seen.add(key)
            sources.append(
                {
                    "title": title,
                    "source": source,
                    "source_type": doc.get("source_type", "curated_runbook"),
                }
            )
    return sources


def _suggested_research_question(state: dict) -> str:
    service = state.get("resolved_service") or state.get("service_hint")
    incident_type = state.get("incident_type")
    parts = ["What are the likely causes and remediation steps for"]
    if incident_type and incident_type != "unknown":
        parts.append(incident_type.replace("_", " "))
    parts.append("affecting")
    parts.append(service or "the affected service")
    text = (state.get("incident_text") or "").strip()
    if text:
        snippet = text if len(text) <= 160 else text[:160] + "..."
        return f"{' '.join(parts)}? Incident: {snippet}"
    return f"{' '.join(parts)}?"


def build_triage_result(state: dict) -> dict:
    notes = state.get("retrieved_notes", [])
    return {
        "input_rejected": state.get("input_rejected", False),
        "incident_type": state.get("incident_type"),
        "severity": state.get("severity"),
        "risk_level": state.get("risk_level"),
        "human_approval_required": state.get("human_approval_required", False),
        "service_hint": state.get("service_hint"),
        "service_resolved": state.get("service_resolved"),
        "resolved_service": state.get("resolved_service"),
        "selected_tools": state.get("selected_tools", []),
        "final_response": state.get("final_response", ""),
        "sources": _dedupe_sources(state.get("retrieved_docs", [])),
        "kb_coverage": state.get("kb_coverage", 0.0),
        "kb_coverage_weak": state.get("kb_coverage_weak", False),
        "used_research_notes": bool(notes),
        "note_sources": _dedupe_sources(notes),
        "suggested_research_question": _suggested_research_question(state),
    }
