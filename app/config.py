import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    classifier_model: str = "gpt-4o-mini"
    responder_model: str = "gpt-4o"
    embedding_model: str = "text-embedding-3-small"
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
