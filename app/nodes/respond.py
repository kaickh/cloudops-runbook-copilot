import json

from app.models import get_chat_model
from app.prompts import ESCALATION_RESPONSE_PROMPT, RESPONSE_PROMPT
from app.state import IncidentState


def _format_runbook_context(docs: list[dict]) -> str:
    if not docs:
        return "No runbook excerpts retrieved."
    sections = []
    for doc in docs:
        title = doc.get("title", "Untitled")
        source = doc.get("source", "unknown")
        chunk = doc.get("chunk", "")
        sections.append(f"### {title} (source: {source})\n{chunk}")
    return "\n\n".join(sections)


def _format_tool_context(tool_results: dict, *, resolved: bool = True) -> str:
    if not tool_results:
        return "No tool results available."

    parts: list[str] = []
    if not resolved:
        parts.append(
            "NOTE: Telemetry below is generic/default because no known service could be "
            "resolved. Do NOT treat it as confirmed service-specific evidence."
        )
    parts.extend(
        f"**{name}**:\n```json\n{json.dumps(result, indent=2)}\n```"
        for name, result in tool_results.items()
    )
    return "\n\n".join(parts)


def generate_standard_response(state: IncidentState) -> IncidentState:
    messages = RESPONSE_PROMPT.format_messages(
        incident_type=state.get("incident_type", "unknown"),
        severity=state.get("severity", "unknown"),
        confidence=state.get("confidence", 0.0),
        service_hint=state.get("service_hint") or "unknown",
        environment=state.get("environment", "unknown"),
        runbook_context=_format_runbook_context(state.get("retrieved_docs", [])),
        tool_context=_format_tool_context(
            state.get("tool_results", {}),
            resolved=state.get("service_resolved", True),
        ),
    )

    model = get_chat_model("responder")
    final_response = ""
    for chunk in model.stream(messages):
        content = chunk.content
        if content:
            print(content, end="", flush=True)
            final_response += content
    print()

    return {"final_response": final_response, "response_streamed": True}


def generate_escalation_safe_response(state: IncidentState) -> IncidentState:
    messages = ESCALATION_RESPONSE_PROMPT.format_messages(
        incident_type=state.get("incident_type", "unknown"),
        severity=state.get("severity", "unknown"),
        confidence=state.get("confidence", 0.0),
        service_hint=state.get("service_hint") or "unknown",
        environment=state.get("environment", "unknown"),
        runbook_context=_format_runbook_context(state.get("retrieved_docs", [])),
        tool_context=_format_tool_context(
            state.get("tool_results", {}),
            resolved=state.get("service_resolved", True),
        ),
    )

    model = get_chat_model("responder")
    final_response = ""
    for chunk in model.stream(messages):
        content = chunk.content
        if content:
            print(content, end="", flush=True)
            final_response += content
    print()

    return {"final_response": final_response, "response_streamed": True}
