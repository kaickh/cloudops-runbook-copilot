import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    # Provider-agnostic model selection. `*_provider` values are LangChain
    # provider ids (e.g. "openai", "anthropic", "google_genai"); model names are
    # provider-specific. Override any of these via environment variables to swap
    # providers without code changes (the matching langchain-<provider> package
    # and credentials must be installed/configured).
    llm_provider: str = field(
        default_factory=lambda: os.getenv("LLM_PROVIDER", "openai")
    )
    classifier_model: str = field(
        default_factory=lambda: os.getenv("CLASSIFIER_MODEL", "gpt-4o-mini")
    )
    responder_model: str = field(
        default_factory=lambda: os.getenv("RESPONDER_MODEL", "gpt-4o")
    )
    embedding_provider: str = field(
        default_factory=lambda: os.getenv("EMBEDDING_PROVIDER", "openai")
    )
    embedding_model: str = field(
        default_factory=lambda: os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    )
    runbooks_dir: Path = ROOT / "kb" / "runbooks"
    fixtures_dir: Path = ROOT / "fixtures"
    vectorstore_dir: Path = ROOT / ".chroma"
    collection_name: str = "runbooks"
    retrieval_k: int = 4
    langsmith_enabled: bool = field(
        default_factory=lambda: os.getenv("LANGCHAIN_TRACING_V2", "").lower() == "true"
        and bool(os.getenv("LANGCHAIN_API_KEY"))
    )


settings = Settings()


def build_run_config(
    environment: str,
    service_hint: str | None = None,
    **extra_metadata: str,
) -> dict:
    metadata = {
        "app": "cloudops-runbook-copilot",
        "environment": environment,
        "service_hint": service_hint,
        "assignment": "agent-engineer-take-home",
        **extra_metadata,
    }
    return {
        "metadata": metadata,
        "tags": ["take-home", "langgraph", "incident-triage"],
    }
