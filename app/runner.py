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


def build_triage_result(state: dict) -> dict:
    sources: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for doc in state.get("retrieved_docs", []):
        title = doc.get("title", "")
        source = doc.get("source", "")
        key = (title, source)
        if key not in seen:
            seen.add(key)
            sources.append({"title": title, "source": source})

    return {
        "incident_type": state.get("incident_type"),
        "severity": state.get("severity"),
        "risk_level": state.get("risk_level"),
        "human_approval_required": state.get("human_approval_required", False),
        "service_hint": state.get("service_hint"),
        "service_resolved": state.get("service_resolved"),
        "resolved_service": state.get("resolved_service"),
        "selected_tools": state.get("selected_tools", []),
        "final_response": state.get("final_response", ""),
        "sources": sources,
    }
