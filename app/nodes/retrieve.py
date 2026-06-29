from app.rag.retriever import retrieve
from app.state import IncidentState


def retrieve_runbooks(state: IncidentState) -> IncidentState:
    query = state.get("redacted_text") or state.get("incident_text", "")
    return {"retrieved_docs": retrieve(query)}
