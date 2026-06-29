from app.nodes.tools import execute_tools, select_tools
from app.tools.cloudops import get_service_health

_ALL_TOOLS = [
    "get_service_health",
    "get_active_alerts",
    "get_recent_deployments",
    "get_dependency_status",
]
_ALWAYS_ON_TOOLS = ["get_service_health", "get_active_alerts"]
_DEPLOYMENT_REGRESSION_TOOLS = [
    "get_service_health",
    "get_active_alerts",
    "get_recent_deployments",
]


def test_select_tools_deployment_regression_includes_deployments():
    result = select_tools({"incident_type": "deployment_regression"})
    assert result["selected_tools"] == _DEPLOYMENT_REGRESSION_TOOLS


def test_select_tools_dependency_type_includes_dependency_status():
    result = select_tools({"incident_type": "latency"})
    assert result["selected_tools"] == [
        "get_service_health",
        "get_active_alerts",
        "get_dependency_status",
    ]


def test_select_tools_unknown_type_returns_only_always_on():
    result = select_tools({"incident_type": "unknown"})
    assert result["selected_tools"] == _ALWAYS_ON_TOOLS


def test_execute_tools_populates_tool_results():
    state = {
        "incident_type": "deployment_regression",
        "service_hint": "payments-api",
        "environment": "prod",
    }
    state.update(select_tools(state))
    result = execute_tools(state)

    assert set(result["tool_results"]) == set(_DEPLOYMENT_REGRESSION_TOOLS)
    for name in _DEPLOYMENT_REGRESSION_TOOLS:
        assert result["tool_results"][name] is not None


def test_tool_invoke_is_deterministic():
    args = {"service_name": "payments-api", "environment": "prod"}
    first = get_service_health.invoke(args)
    second = get_service_health.invoke(args)
    assert first == second


def test_execute_tools_is_deterministic():
    state = {
        "incident_type": "deployment_regression",
        "service_hint": "checkout-api",
        "environment": "prod",
        "selected_tools": _ALL_TOOLS,
    }
    first = execute_tools(state)
    second = execute_tools(state)
    assert first == second
