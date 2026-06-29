from app.state import IncidentState

_HIGH_RISK_INCIDENT_TYPES = {"deployment_regression", "database", "security"}


def assess_risk(state: IncidentState) -> IncidentState:
    severity = state.get("severity")
    environment = state.get("environment")
    incident_type = state.get("incident_type")
    confidence = state.get("confidence", 1.0)

    is_high = (
        severity == "SEV-1"
        or (
            environment == "prod"
            and incident_type in _HIGH_RISK_INCIDENT_TYPES
        )
        or confidence < 0.65
    )

    if is_high:
        risk_level = "high"
    elif environment == "prod":
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "risk_level": risk_level,
        "human_approval_required": risk_level == "high",
    }
