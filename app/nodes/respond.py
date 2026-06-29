import json

from app.models import get_chat_model
from app.prompts import ESCALATION_RESPONSE_PROMPT, RESPONSE_PROMPT
from app.state import IncidentState


def _doc_heading(doc: dict) -> str:
    title = doc.get("title", "Untitled")
    section = doc.get("section", "")
    source = doc.get("source", "unknown")
    label = f"{title} > {section}" if section and section != title else title
    return f"### {label} (source: {source})"


def _format_runbook_context(docs: list[dict]) -> str:
    if not docs:
        return "No runbook excerpts retrieved."
    sections = []
    for doc in docs:
        sections.append(f"{_doc_heading(doc)}\n{doc.get('chunk', '')}")
    return "\n\n".join(sections)


def _format_notes_context(notes: list[dict]) -> str:
    if not notes:
        return "No research notes available."
    sections = [
        "WARNING: The following are UNVERIFIED, AI-generated research notes, not "
        "curated runbooks. Treat as supplementary leads only and label any reliance "
        "on them as unverified."
    ]
    for note in notes:
        sections.append(f"{_doc_heading(note)}\n{note.get('chunk', '')}")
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
        notes_context=_format_notes_context(state.get("retrieved_notes", [])),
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
            final_response += content

    return {"final_response": final_response}


def generate_escalation_safe_response(state: IncidentState) -> IncidentState:
    messages = ESCALATION_RESPONSE_PROMPT.format_messages(
        incident_type=state.get("incident_type", "unknown"),
        severity=state.get("severity", "unknown"),
        confidence=state.get("confidence", 0.0),
        service_hint=state.get("service_hint") or "unknown",
        environment=state.get("environment", "unknown"),
        runbook_context=_format_runbook_context(state.get("retrieved_docs", [])),
        notes_context=_format_notes_context(state.get("retrieved_notes", [])),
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
            final_response += content

    return {"final_response": final_response}
