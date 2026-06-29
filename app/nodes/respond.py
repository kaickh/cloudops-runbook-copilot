from app.state import IncidentState


def generate_standard_response(state: IncidentState) -> IncidentState:
    return {"final_response": "(stub) standard triage summary"}


def generate_escalation_safe_response(state: IncidentState) -> IncidentState:
    return {"final_response": "(stub) escalation-safe triage summary"}
