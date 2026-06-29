from app.state import IncidentState


def assess_risk(state: IncidentState) -> IncidentState:
    return {"risk_level": "low", "human_approval_required": False}
