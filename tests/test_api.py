from fastapi.testclient import TestClient

from app.api import _sse, app
from app.runner import build_triage_result


def test_health_endpoint():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_build_triage_result_maps_fields_and_dedupes_sources():
    state = {
        "incident_type": "deployment_regression",
        "severity": "SEV-1",
        "risk_level": "high",
        "human_approval_required": True,
        "service_hint": "checkout-api",
        "service_resolved": True,
        "resolved_service": "checkout-api",
        "selected_tools": ["get_service_health", "get_active_alerts"],
        "final_response": "## Summary\nRollback recommended.",
        "retrieved_docs": [
            {"title": "Checkout 5xx", "source": "/kb/checkout.md"},
            {"title": "Checkout 5xx", "source": "/kb/checkout.md"},
            {"title": "Rollback Policy", "source": "/kb/rollback.md"},
        ],
    }

    result = build_triage_result(state)

    assert result["incident_type"] == "deployment_regression"
    assert result["severity"] == "SEV-1"
    assert result["risk_level"] == "high"
    assert result["human_approval_required"] is True
    assert result["service_hint"] == "checkout-api"
    assert result["final_response"].startswith("## Summary")
    assert len(result["sources"]) == 2
    assert result["sources"][0]["title"] == "Checkout 5xx"


def test_sse_token_event_format():
    event = _sse("token", '"hello"')
    assert event == 'event: token\ndata: "hello"\n\n'


def test_sse_done_event_format():
    payload = '{"incident_type":"latency"}'
    event = _sse("done", payload)
    assert event == f"event: done\ndata: {payload}\n\n"
