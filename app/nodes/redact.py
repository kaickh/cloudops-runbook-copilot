import re

from app.state import IncidentState

_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b\w+://[^:]+:[^@\s]+@[^\s/]+/\S+"), "DATABASE_URL"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "EMAIL"),
    (
        re.compile(
            r"(?:(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4})\b"
        ),
        "PHONE",
    ),
    (re.compile(r"Bearer\s+\S+", re.IGNORECASE), "BEARER_TOKEN"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS_ACCESS_KEY"),
    (
        re.compile(
            r"(?:sk|pk|api|key|token)[-_]?[a-zA-Z0-9_-]{12,}",
            re.IGNORECASE,
        ),
        "GENERIC_SECRET",
    ),
]


def redact_text(text: str) -> str:
    for pattern, label in _PATTERNS:
        text = pattern.sub(f"[{label}]", text)
    return text


def redact_sensitive_data(state: IncidentState) -> IncidentState:
    return {"redacted_text": redact_text(state.get("incident_text", ""))}
