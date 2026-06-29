from app.nodes.respond import _format_tool_context
from app.nodes.tools import execute_tools, select_tools
from app.tools.cloudops import get_service_health, known_services, resolve_service


def test_known_services_excludes_default():
    services = known_services()
    assert "checkout-api" in services
    assert "payments-api" in services
    assert "default" not in services


def test_resolve_service_exact_slug():
    assert resolve_service("checkout-api") == "checkout-api"


def test_resolve_service_human_readable_name():
    assert resolve_service("Checkout API") == "checkout-api"


def test_resolve_service_short_name_adds_api_suffix():
    assert resolve_service("checkout") == "checkout-api"
    assert resolve_service("payments") == "payments-api"


def test_resolve_service_unknown_returns_none():
    assert resolve_service("totally-unknown-service") is None


def test_resolve_service_none_returns_none():
    assert resolve_service(None) is None


def test_execute_tools_unresolved_uses_default_telemetry():
    state = {
        "incident_type": "deployment_regression",
        "service_hint": "Totally Unknown Service",
        "environment": "prod",
    }
    state.update(select_tools(state))
    result = execute_tools(state)

    assert result["service_resolved"] is False
    assert result["resolved_service"] is None
    assert "service_hint" not in result

    expected_health = get_service_health.invoke(
        {"service_name": "unknown", "environment": "prod"}
    )
    assert result["tool_results"]["get_service_health"] == expected_health


def test_execute_tools_resolves_and_canonicalizes_hint():
    state = {
        "incident_type": "deployment_regression",
        "service_hint": "Checkout API",
        "environment": "prod",
    }
    state.update(select_tools(state))
    result = execute_tools(state)

    assert result["service_resolved"] is True
    assert result["resolved_service"] == "checkout-api"
    assert result["service_hint"] == "checkout-api"
    assert result["tool_results"]["get_service_health"]["error_rate"] == 0.12


def test_format_tool_context_prepends_note_when_unresolved():
    context = _format_tool_context(
        {"get_service_health": {"status": "healthy"}},
        resolved=False,
    )
    assert "NOTE:" in context
    assert "generic/default" in context


def test_format_tool_context_no_note_when_resolved():
    context = _format_tool_context(
        {"get_service_health": {"status": "healthy"}},
        resolved=True,
    )
    assert "NOTE:" not in context
