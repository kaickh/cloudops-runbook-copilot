from collections.abc import Iterator
from typing import Any

from langchain_core.messages import BaseMessageChunk

from app.config import settings
from app.research.graph import build_research_graph
from app.research.state import ResearchState

_RECURSION_LIMIT = settings.max_research_iterations * 4 + 10


def _initial_state(question: str, incident_context: str | None) -> ResearchState:
    state: ResearchState = {"question": question}
    if incident_context:
        state["incident_context"] = incident_context
    return state


def _dedupe_sources(sources: list[dict]) -> list[dict[str, str]]:
    seen: set[str] = set()
    out: list[dict[str, str]] = []
    for source in sources:
        url = source.get("url")
        if url and url not in seen:
            seen.add(url)
            out.append({"url": url, "title": source.get("title", "")})
    return out


def build_research_result(state: dict) -> dict:
    return {
        "question": state.get("question", ""),
        "report": state.get("report", ""),
        "sources": _dedupe_sources(state.get("sources", [])),
        "iterations": state.get("iterations", 0),
        "sub_queries": state.get("sub_queries", []),
        "input_rejected": state.get("input_rejected", False),
    }


def run_research(
    question: str,
    incident_context: str | None = None,
    config: dict | None = None,
) -> dict:
    graph = build_research_graph()
    run_config = {"recursion_limit": _RECURSION_LIMIT, **(config or {})}
    return graph.invoke(
        _initial_state(question, incident_context), config=run_config
    )


def _trace_for_update(node: str, payload: dict) -> dict | None:
    if node == "plan_queries":
        return {
            "stage": "plan",
            "iteration": payload.get("iterations"),
            "queries": payload.get("sub_queries", []),
        }
    if node == "search_web":
        return {
            "stage": "search",
            "results_count": len(payload.get("search_results", [])),
        }
    if node == "read_sources":
        return {
            "stage": "read",
            "sources": [
                {"title": s.get("title", ""), "url": s.get("url", "")}
                for s in payload.get("sources", [])
            ],
        }
    if node == "reflect":
        return {
            "stage": "reflect",
            "is_sufficient": payload.get("is_sufficient"),
            "gaps": payload.get("gaps", []),
        }
    if node == "synthesize_report":
        return {"stage": "synthesize"}
    return None


def stream_research_events(
    question: str,
    incident_context: str | None = None,
    config: dict | None = None,
) -> Iterator[tuple[str, Any]]:
    graph = build_research_graph()
    run_config = {"recursion_limit": _RECURSION_LIMIT, **(config or {})}
    final_state: dict | None = None

    for mode, payload in graph.stream(
        _initial_state(question, incident_context),
        config=run_config,
        stream_mode=["updates", "messages", "values"],
    ):
        if mode == "updates":
            for node, node_payload in payload.items():
                trace = _trace_for_update(node, node_payload or {})
                if trace is not None:
                    yield ("trace", trace)
        elif mode == "messages":
            message_chunk, metadata = payload
            if metadata.get("langgraph_node") == "synthesize_report" and isinstance(
                message_chunk, BaseMessageChunk
            ):
                content = message_chunk.content
                if isinstance(content, str) and content:
                    yield ("token", content)
        elif mode == "values":
            final_state = payload

    if final_state is not None:
        yield ("final", final_state)
