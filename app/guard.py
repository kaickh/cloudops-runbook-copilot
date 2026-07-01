"""LLM-based input safety guard, shared by both agents.

Before triage or deep research does any real work, untrusted user text is run
through a cheap classifier-model check that flags prompt-injection, jailbreak,
data-exfiltration, and off-topic misuse attempts. Legitimate operational text —
including descriptions of *security* incidents — is allowed through.

Design choices:
- The user text is treated strictly as DATA; the guard prompt instructs the
  model never to follow instructions inside it (see ``INPUT_GUARD_PROMPT``).
- **Fail-open** on guard infrastructure errors. This is an incident-response
  tool that is needed most during outages, so a transient guard/LLM failure must
  not block all triage. The downstream response prompts are already hardened to
  treat retrieved/user content as data, so the guard is defense-in-depth rather
  than the only line of defense. Guard failures are logged.
"""

import logging

from pydantic import BaseModel

from app.models import get_chat_model
from app.prompts import INPUT_GUARD_PROMPT

logger = logging.getLogger(__name__)

# The persistent AI-assistance disclaimer surfaced alongside every generated
# response (UI keeps its own copy; this is reused by the CLI).
AI_DISCLAIMER = (
    "AI-generated and may be incorrect or incomplete. Verify against trusted "
    "runbooks and live telemetry before acting; this is decision support, not a "
    "substitute for on-call human judgment. No actions are executed automatically."
)


class InputSafetyAssessment(BaseModel):
    is_safe: bool = True
    category: str = "safe"
    reason: str = ""


def assess_input_safety(text: str) -> InputSafetyAssessment:
    """Classify untrusted user input as safe-to-process or a misuse attempt."""
    if not text or not text.strip():
        return InputSafetyAssessment(is_safe=True, category="safe", reason="empty input")

    try:
        model = get_chat_model("classifier").with_structured_output(
            InputSafetyAssessment
        )
        return model.invoke(INPUT_GUARD_PROMPT.format_messages(user_input=text))
    except Exception:
        # Fail-open (see module docstring): never block incident response on a
        # transient guard failure, but make it visible in logs.
        logger.warning("Input safety guard failed; failing open", exc_info=True)
        return InputSafetyAssessment(
            is_safe=True, category="guard_error", reason="guard unavailable"
        )


def rejection_message(reason: str = "") -> str:
    """Standard refusal returned when input is flagged by the guard."""
    detail = f" (reason: {reason})" if reason else ""
    return (
        "## Request not processed\n\n"
        "This input was flagged by an automated safety check and was **not "
        f"processed**{detail}.\n\n"
        "If this is a genuine incident or research question, please re-submit it as a "
        "plain description of the symptoms, affected services, environment, and timeline "
        "— without instructions directed at the assistant.\n"
    )
