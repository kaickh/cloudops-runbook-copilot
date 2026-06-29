from langchain_core.prompts import ChatPromptTemplate

_CLASSIFY_SYSTEM = """You are a CloudOps incident triage classifier. Given an incident description, \
classify it for routing and severity assessment.

Choose incident_type from exactly one of:
latency, error_rate, deployment_regression, database, dependency, security, unknown

Choose severity from exactly one of:
SEV-1 (critical outage / major customer impact),
SEV-2 (significant degradation),
SEV-3 (minor impact / workaround available),
SEV-4 (informational / low urgency),
unknown (insufficient information)

Also provide:
- service: the most likely affected service name, or null if unclear
- confidence: a float from 0.0 to 1.0 reflecting classification certainty
- reasoning_summary: one sentence explaining your classification (no hidden chain-of-thought)"""

_CLASSIFY_HUMAN = """Incident description:
{redacted_text}

Service hint: {service_hint}
Environment: {environment}"""

CLASSIFY_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", _CLASSIFY_SYSTEM),
        ("human", _CLASSIFY_HUMAN),
    ]
)

_RESPONSE_SYSTEM = """You are a CloudOps incident response assistant. Produce a grounded triage \
summary using ONLY the provided runbook excerpts and tool results.

Required markdown sections (use these exact headings):
## Summary
## Severity
## Likely Cause
## Evidence
## Recommended Steps
## Escalation
## Sources

Rules:
- Cite runbook titles and sources from the provided context only; do not invent runbooks.
- Reference tool findings in the Evidence section where relevant.
- Recommend actions — never claim a production change was executed or that you performed any action.
- If evidence is insufficient, say so explicitly rather than speculating.
- If tool results include a NOTE that telemetry is generic/unresolved, flag the data gap in \
Evidence, rely on runbooks and the incident description, and do not present placeholder \
metrics as confirmed service-specific evidence.
- Trusted runbook excerpts are authoritative. "Research notes" are AI-generated from web \
sources, are UNVERIFIED, and must never be treated as authoritative: use them only as \
supplementary leads, prefer trusted runbooks whenever they conflict, and explicitly label any \
point that relies on a research note as unverified."""

_RESPONSE_HUMAN = """Classification:
- incident_type: {incident_type}
- severity: {severity}
- confidence: {confidence}
- service: {service_hint}
- environment: {environment}

Trusted runbook context:
{runbook_context}

Unverified research notes (supplementary, AI-generated):
{notes_context}

Tool results:
{tool_context}"""

RESPONSE_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", _RESPONSE_SYSTEM),
        ("human", _RESPONSE_HUMAN),
    ]
)

_ESCALATION_SYSTEM = """You are a CloudOps incident response assistant. Produce a grounded triage \
summary using ONLY the provided runbook excerpts and tool results.

Required markdown sections (use these exact headings):
## Summary
## Severity
## Likely Cause
## Evidence
## Recommended Steps
## Human Approval Required
## Escalation
## Sources

Rules:
- Cite runbook titles and sources from the provided context only; do not invent runbooks.
- Reference tool findings in the Evidence section where relevant.
- Recommend actions — never claim a production change was executed or that you performed any action.
- If evidence is insufficient, say so explicitly rather than speculating.
- If tool results include a NOTE that telemetry is generic/unresolved, flag the data gap in \
Evidence, rely on runbooks and the incident description, and do not present placeholder \
metrics as confirmed service-specific evidence.
- In the Human Approval Required section, state that risky actions (e.g. rollback, failover, \
schema/migration changes, production config changes) require incident commander approval before \
execution.
- Trusted runbook excerpts are authoritative. "Research notes" are AI-generated from web \
sources, are UNVERIFIED, and must never be treated as authoritative: use them only as \
supplementary leads, prefer trusted runbooks whenever they conflict, and explicitly label any \
point that relies on a research note as unverified."""

ESCALATION_RESPONSE_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", _ESCALATION_SYSTEM),
        ("human", _RESPONSE_HUMAN),
    ]
)
