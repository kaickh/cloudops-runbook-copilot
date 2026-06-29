from app.state import IncidentState


def select_tools(state: IncidentState) -> IncidentState:
    return {"selected_tools": ["get_service_health", "get_active_alerts"]}


def execute_tools(state: IncidentState) -> IncidentState:
    return {"tool_results": {}}
