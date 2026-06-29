from app.state import IncidentState
from app.tools.cloudops import TOOL_REGISTRY, resolve_service

_ALWAYS_ON_TOOLS = ["get_service_health", "get_active_alerts"]
_DEPLOYMENT_TOOLS = ["get_recent_deployments"]
_DEPENDENCY_TOOLS = ["get_dependency_status"]
_DEPENDENCY_INCIDENT_TYPES = frozenset(
    {"database", "latency", "error_rate", "dependency"}
)


def select_tools(state: IncidentState) -> IncidentState:
    selected = list(_ALWAYS_ON_TOOLS)
    incident_type = state.get("incident_type")

    if incident_type == "deployment_regression":
        selected.extend(_DEPLOYMENT_TOOLS)
    if incident_type in _DEPENDENCY_INCIDENT_TYPES:
        selected.extend(_DEPENDENCY_TOOLS)

    return {"selected_tools": selected}


def execute_tools(state: IncidentState) -> IncidentState:
    resolved = resolve_service(state.get("service_hint"))
    service_resolved = resolved is not None
    service_name = resolved or "unknown"
    environment = state.get("environment") or "unknown"
    args = {"service_name": service_name, "environment": environment}

    tool_results = {}
    for name in state.get("selected_tools", []):
        tool_results[name] = TOOL_REGISTRY[name].invoke(args)

    output: IncidentState = {
        "tool_results": tool_results,
        "service_resolved": service_resolved,
        "resolved_service": resolved,
    }
    if service_resolved:
        output["service_hint"] = resolved

    return output
