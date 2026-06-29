from app.state import IncidentState


def classify_incident(state: IncidentState) -> IncidentState:
    return {
        "incident_type": "unknown",
        "severity": "unknown",
        "confidence": 0.5,
    }
