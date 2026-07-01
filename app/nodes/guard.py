from app.guard import assess_input_safety, rejection_message
from app.state import IncidentState


def validate_input(state: IncidentState) -> IncidentState:
    """LLM-based safety check on (redacted) incident text before any real work."""
    text = state.get("redacted_text") or state.get("incident_text", "")
    assessment = assess_input_safety(text)
    reason = "" if assessment.is_safe else f"{assessment.category}: {assessment.reason}"
    return {
        "input_safe": assessment.is_safe,
        "input_rejection_reason": reason,
        "trace_metadata": {
            **state.get("trace_metadata", {}),
            "input_guard": {
                "is_safe": assessment.is_safe,
                "category": assessment.category,
            },
        },
    }


def reject_input(state: IncidentState) -> IncidentState:
    """Terminal node for flagged input: return a refusal, do no triage."""
    return {
        "final_response": rejection_message(state.get("input_rejection_reason", "")),
        "input_rejected": True,
        "incident_type": "unknown",
        "severity": "unknown",
        "risk_level": "low",
        "human_approval_required": False,
        "selected_tools": [],
    }
