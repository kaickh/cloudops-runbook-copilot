from pydantic import BaseModel

from app.models import get_chat_model
from app.prompts import CLASSIFY_PROMPT
from app.state import IncidentState

_INCIDENT_TYPES = {
    "latency",
    "error_rate",
    "deployment_regression",
    "database",
    "dependency",
    "security",
    "unknown",
}
_SEVERITIES = {"SEV-1", "SEV-2", "SEV-3", "SEV-4", "unknown"}


class Classification(BaseModel):
    incident_type: str
    severity: str
    service: str | None
    confidence: float
    reasoning_summary: str


def _coerce(value: str, allowed: set[str], default: str) -> str:
    for candidate in (value, value.lower(), value.upper()):
        if candidate in allowed:
            return candidate
    return default


def _clamp_confidence(value: float) -> float:
    return max(0.0, min(1.0, value))


def classify_incident(state: IncidentState) -> IncidentState:
    model = get_chat_model("classifier").with_structured_output(Classification)
    result: Classification = model.invoke(
        CLASSIFY_PROMPT.format_messages(
            redacted_text=state.get("redacted_text", ""),
            service_hint=state.get("service_hint") or "",
            environment=state.get("environment", "unknown"),
        )
    )

    output: IncidentState = {
        "incident_type": _coerce(result.incident_type, _INCIDENT_TYPES, "unknown"),
        "severity": _coerce(result.severity, _SEVERITIES, "unknown"),
        "confidence": _clamp_confidence(result.confidence),
        "trace_metadata": {
            **state.get("trace_metadata", {}),
            "classification_reasoning": result.reasoning_summary,
        },
    }

    if not state.get("service_hint") and result.service:
        output["service_hint"] = result.service

    return output
