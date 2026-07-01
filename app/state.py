from typing import Any, Literal, Optional, TypedDict

Environment = Literal["dev", "qa", "stage", "prod", "unknown"]
IncidentType = Literal[
    "latency",
    "error_rate",
    "deployment_regression",
    "database",
    "dependency",
    "security",
    "unknown",
]
Severity = Literal["SEV-1", "SEV-2", "SEV-3", "SEV-4", "unknown"]
RiskLevel = Literal["low", "medium", "high"]


class IncidentState(TypedDict, total=False):
    incident_text: str
    redacted_text: str
    input_safe: bool
    input_rejected: bool
    input_rejection_reason: str
    service_hint: Optional[str]
    service_resolved: bool
    resolved_service: Optional[str]
    environment: Environment
    incident_type: Optional[IncidentType]
    severity: Optional[Severity]
    confidence: float
    retrieved_docs: list[dict[str, Any]]
    retrieved_notes: list[dict[str, Any]]
    kb_coverage: float
    kb_coverage_weak: bool
    selected_tools: list[str]
    tool_results: dict[str, Any]
    risk_level: Optional[RiskLevel]
    human_approval_required: bool
    final_response: str
    trace_metadata: dict[str, Any]
