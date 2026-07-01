from pydantic import BaseModel, Field

from app.config import settings
from app.guard import assess_input_safety, rejection_message
from app.models import get_chat_model
from app.research.prompts import PLAN_PROMPT, REFLECT_PROMPT, SYNTH_PROMPT
from app.research.state import ResearchState
from app.research.tools import extract_urls, internal_kb_search, web_search

_MAX_EVIDENCE_CHARS = 1500


class SubQueries(BaseModel):
    queries: list[str] = Field(default_factory=list)


class Reflection(BaseModel):
    is_sufficient: bool
    knowledge_gaps: list[str] = Field(default_factory=list)
    follow_up_queries: list[str] = Field(default_factory=list)
    summary: str = ""


def _format_internal_context(docs: list[dict]) -> str:
    if not docs:
        return "None found."
    lines = []
    for doc in docs:
        title = doc.get("title", "Untitled")
        section = doc.get("section", "")
        label = f"{title} > {section}" if section and section != title else title
        lines.append(f"- {label}")
    return "\n".join(lines)


def _format_evidence(sources: list[dict]) -> str:
    if not sources:
        return "No sources read yet."
    blocks = []
    for index, source in enumerate(sources, start=1):
        content = (source.get("content") or "")[:_MAX_EVIDENCE_CHARS]
        blocks.append(
            f"[{index}] {source.get('title', 'Untitled')} - {source.get('url', '')}\n{content}"
        )
    return "\n\n".join(blocks)


def validate_input(state: ResearchState) -> ResearchState:
    """LLM-based safety check on the research question before any web calls."""
    question = state.get("question", "")
    context = state.get("incident_context")
    combined = f"{question}\n\n{context}" if context else question
    assessment = assess_input_safety(combined)
    reason = "" if assessment.is_safe else f"{assessment.category}: {assessment.reason}"
    return {"input_safe": assessment.is_safe, "input_rejection_reason": reason}


def reject_input(state: ResearchState) -> ResearchState:
    """Terminal node for flagged input: return a refusal, do no research."""
    return {
        "report": rejection_message(state.get("input_rejection_reason", "")),
        "input_rejected": True,
    }


def plan_queries(state: ResearchState) -> ResearchState:
    iterations = state.get("iterations", 0)

    # First pass: capture what our trusted KB already covers, once.
    internal_context = state.get("internal_context")
    if internal_context is None:
        internal_context = internal_kb_search(state.get("question", ""))

    model = get_chat_model("classifier").with_structured_output(SubQueries)
    result: SubQueries = model.invoke(
        PLAN_PROMPT.format_messages(
            question=state.get("question", ""),
            incident_context=state.get("incident_context") or "None",
            gaps="\n".join(state.get("gaps", [])) or "None",
            internal_context=_format_internal_context(internal_context),
        )
    )

    queries = [q.strip() for q in result.queries if q.strip()][:5]
    return {
        "sub_queries": queries,
        "iterations": iterations + 1,
        "internal_context": internal_context,
    }


def search_web(state: ResearchState) -> ResearchState:
    results: list[dict] = []
    for query in state.get("sub_queries", []):
        results.extend(web_search(query))
    return {"search_results": results}


def read_sources(state: ResearchState) -> ResearchState:
    already_read = {s.get("url") for s in state.get("sources", [])}

    # Rank this round's search hits by score, dedupe, skip already-read URLs.
    ranked = sorted(
        state.get("search_results", []),
        key=lambda r: r.get("score") or 0.0,
        reverse=True,
    )
    to_read: list[str] = []
    meta_by_url: dict[str, dict] = {}
    for hit in ranked:
        url = hit.get("url")
        if not url or url in already_read or url in meta_by_url:
            continue
        meta_by_url[url] = hit
        to_read.append(url)
        if len(to_read) >= settings.max_sources_to_read:
            break

    extracted = extract_urls(to_read)
    new_sources = []
    for item in extracted:
        url = item.get("url")
        hit = meta_by_url.get(url, {})
        content = item.get("content") or hit.get("content", "")
        new_sources.append(
            {
                "url": url,
                "title": hit.get("title", ""),
                "content": content,
                "score": hit.get("score"),
            }
        )
    return {"sources": new_sources}


def reflect(state: ResearchState) -> ResearchState:
    sources = state.get("sources", [])
    model = get_chat_model("classifier").with_structured_output(Reflection)
    result: Reflection = model.invoke(
        REFLECT_PROMPT.format_messages(
            question=state.get("question", ""),
            source_count=len(sources),
            evidence=_format_evidence(sources),
        )
    )
    return {
        "is_sufficient": result.is_sufficient,
        "gaps": result.follow_up_queries or result.knowledge_gaps,
    }


def synthesize_report(state: ResearchState) -> ResearchState:
    messages = SYNTH_PROMPT.format_messages(
        question=state.get("question", ""),
        incident_context=state.get("incident_context") or "None",
        internal_context=_format_internal_context(state.get("internal_context", [])),
        evidence=_format_evidence(state.get("sources", [])),
    )
    model = get_chat_model("responder")
    report = ""
    for chunk in model.stream(messages):
        content = chunk.content
        if content:
            report += content
    return {"report": report}
