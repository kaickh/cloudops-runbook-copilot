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

    return {
        "incident_type_match": incident_type_match,
        "severity_match": severity_match,
        "approval_match": approval_match,
        "tools_match": tools_match,
        "keyword_coverage": keyword_coverage,
    }
