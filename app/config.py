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

    # --- Knowledge base trust tiers ---
    # Trusted corpus = curated seed runbooks + human-promoted research notes +
    # human-authored uploads (all in the `collection_name` Chroma collection).
    # Research notes = AI-generated drafts kept in a SEPARATE collection and
    # never auto-promoted into the trusted tier.
    runbooks_dir: Path = ROOT / "kb" / "runbooks"
    promoted_dir: Path = ROOT / "kb" / "promoted"
    research_notes_dir: Path = ROOT / "kb" / "research_notes"
    fixtures_dir: Path = ROOT / "fixtures"
    vectorstore_dir: Path = ROOT / ".chroma"
    collection_name: str = "runbooks"
    notes_collection_name: str = "research_notes"

    # Upload/save safety limits for knowledge-base documents.
    max_runbook_bytes: int = 1_000_000
    allowed_runbook_suffixes: tuple[str, ...] = (".md", ".markdown", ".txt")

    # --- Retrieval / reranking ---
    # Cast a wide net (fetch_k) with hybrid search, then rerank down to k.
    retrieval_k: int = 4
    retrieval_fetch_k: int = 20
    rerank_enabled: bool = field(
        default_factory=lambda: os.getenv("RERANK_ENABLED", "true").lower() == "true"
    )
    reranker_model: str = field(
        default_factory=lambda: os.getenv("RERANKER_MODEL", "ms-marco-MiniLM-L-12-v2")
    )
    bm25_weight: float = 0.4
    dense_weight: float = 0.6
    # Triage flags weak KB coverage (and offers deep research) when the top
    # trusted rerank score falls below this threshold.
    coverage_threshold: float = field(
        default_factory=lambda: float(os.getenv("COVERAGE_THRESHOLD", "0.30"))
    )

    # --- Deep research agent ---
    max_research_iterations: int = field(
        default_factory=lambda: int(os.getenv("MAX_RESEARCH_ITERATIONS", "3"))
    )
    tavily_max_results: int = field(
        default_factory=lambda: int(os.getenv("TAVILY_MAX_RESULTS", "5"))
    )
    max_sources_to_read: int = field(
        default_factory=lambda: int(os.getenv("MAX_SOURCES_TO_READ", "4"))
    )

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
