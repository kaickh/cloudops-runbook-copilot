from app.config import settings
from app.rag.retriever import retrieve_notes, retrieve_trusted
from app.state import IncidentState


def retrieve_runbooks(state: IncidentState) -> IncidentState:
    query = state.get("redacted_text") or state.get("incident_text", "")
    docs = retrieve_trusted(
        query,
        incident_type=state.get("incident_type"),
        service=state.get("service_hint"),
    )

    top_score = docs[0]["score"] if docs and docs[0].get("score") is not None else 0.0
    coverage = float(top_score)
    coverage_weak = coverage < settings.coverage_threshold

    output: IncidentState = {
        "retrieved_docs": docs,
        "kb_coverage": coverage,
        "kb_coverage_weak": coverage_weak,
    }

    # Only consult the unverified research-notes tier when the trusted corpus is
    # thin. Notes are clearly labeled and never override curated runbooks.
    if coverage_weak:
        output["retrieved_notes"] = retrieve_notes(query)

    return output
