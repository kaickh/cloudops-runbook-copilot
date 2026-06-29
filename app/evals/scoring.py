import os


def _basename(path: str) -> str:
    return os.path.basename(path)


def _retrieval_scores(result: dict, expected: dict) -> tuple[float, float]:
    """Return (hit_rate, reciprocal_rank) for retrieved trusted docs.

    Measures RAG quality directly: did the expected runbook(s) surface, and how
    high did the first relevant one rank? Cases with no expected_sources are
    treated as N/A (perfect score) so they do not penalize the aggregate.
    """
    expected_sources = {_basename(s) for s in expected.get("expected_sources", [])}
    if not expected_sources:
        return 1.0, 1.0

    ranked = [
        _basename(doc.get("source", ""))
        for doc in result.get("retrieved_docs", [])
    ]
    retrieved = set(ranked)
    hit_rate = len(expected_sources & retrieved) / len(expected_sources)

    reciprocal_rank = 0.0
    for index, source in enumerate(ranked, start=1):
        if source in expected_sources:
            reciprocal_rank = 1.0 / index
            break

    return hit_rate, reciprocal_rank


def score_result(result: dict, expected: dict) -> dict:
    incident_type_match = (
        result.get("incident_type") == expected.get("expected_incident_type")
    )
    severity_match = result.get("severity") == expected.get("expected_severity")
    approval_match = (
        result.get("human_approval_required")
        == expected.get("expected_human_approval_required")
    )

    expected_tools = set(expected.get("expected_tools", []))
    selected_tools = set(result.get("selected_tools", []))
    tools_match = expected_tools <= selected_tools

    keywords = expected.get("expected_keywords", [])
    final_response = result.get("final_response", "").lower()
    if not keywords:
        keyword_coverage = 1.0
    else:
        hits = sum(1 for keyword in keywords if keyword.lower() in final_response)
        keyword_coverage = hits / len(keywords)

    retrieval_hit_rate, reciprocal_rank = _retrieval_scores(result, expected)

    return {
        "incident_type_match": incident_type_match,
        "severity_match": severity_match,
        "approval_match": approval_match,
        "tools_match": tools_match,
        "keyword_coverage": keyword_coverage,
        "retrieval_hit_rate": retrieval_hit_rate,
        "reciprocal_rank": reciprocal_rank,
    }


def score_research_result(result: dict, expected: dict) -> dict:
    """Score a deep-research briefing: citation count + expected term coverage."""
    report = (result.get("report") or "").lower()
    sources = result.get("sources", [])
    min_sources = expected.get("min_sources", 2)

    terms = expected.get("expected_terms", [])
    if terms:
        hits = sum(1 for term in terms if term.lower() in report)
        term_coverage = hits / len(terms)
    else:
        term_coverage = 1.0

    return {
        "source_count": len(sources),
        "enough_sources": len(sources) >= min_sources,
        "term_coverage": term_coverage,
        "has_citations": "[1]" in (result.get("report") or ""),
    }
