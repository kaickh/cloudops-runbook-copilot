from app.state import IncidentState


def redact_sensitive_data(state: IncidentState) -> IncidentState:
    return {"redacted_text": state.get("incident_text", "")}
