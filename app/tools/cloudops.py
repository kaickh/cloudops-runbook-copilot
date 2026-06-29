import json
from functools import lru_cache
from typing import Any

from langchain_core.tools import BaseTool, tool

from app.config import settings

_FIXTURE_FILES = {
    "service_health": "service_health.json",
    "deployments": "deployments.json",
    "alerts": "alerts.json",
    "dependencies": "dependencies.json",
}


@lru_cache
def _load_fixture(name: str) -> dict[str, Any]:
    path = settings.fixtures_dir / _FIXTURE_FILES[name]
    with path.open() as f:
        return json.load(f)


def _lookup(data: dict[str, Any], service: str, env: str) -> Any:
    service_data = data.get(service) or data["default"]
    return service_data.get(env) or service_data["default"]


@tool
def get_service_health(service_name: str, environment: str) -> dict:
    """Return current health metrics (status, error_rate, p95_latency_ms) for a service."""
    return _lookup(_load_fixture("service_health"), service_name, environment)


@tool
def get_recent_deployments(service_name: str, environment: str) -> list[dict]:
    """Return recent deployment events for a service in the given environment."""
    return _lookup(_load_fixture("deployments"), service_name, environment)


@tool
def get_active_alerts(service_name: str, environment: str) -> list[dict]:
    """Return active alerts (name, severity, started_at) for a service."""
    return _lookup(_load_fixture("alerts"), service_name, environment)


@tool
def get_dependency_status(service_name: str, environment: str) -> dict:
    """Return downstream dependency status (database, redis, payment_gateway) for a service."""
    return _lookup(_load_fixture("dependencies"), service_name, environment)


TOOL_REGISTRY: dict[str, BaseTool] = {
    "get_service_health": get_service_health,
    "get_recent_deployments": get_recent_deployments,
    "get_active_alerts": get_active_alerts,
    "get_dependency_status": get_dependency_status,
}
