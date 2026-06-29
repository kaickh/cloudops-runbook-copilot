from app.evals.scoring import score_result


def test_score_result_all_match():
    result = {
        "incident_type": "deployment_regression",
        "severity": "SEV-1",
        "human_approval_required": True,
        "selected_tools": [
            "get_service_health",
            "get_active_alerts",
            "get_recent_deployments",
        ],
        "final_response": "Recommend rollback pending approval after deployment regression.",
    }
    expected = {
        "expected_incident_type": "deployment_regression",
        "expected_severity": "SEV-1",
        "expected_human_approval_required": True,
        "expected_tools": [
            "get_service_health",
            "get_active_alerts",
            "get_recent_deployments",
        ],
        "expected_keywords": ["rollback", "approval"],
    }

    scores = score_result(result, expected)

    assert scores["incident_type_match"] is True
    assert scores["severity_match"] is True
    assert scores["approval_match"] is True
    assert scores["tools_match"] is True
    assert scores["keyword_coverage"] == 1.0


def test_score_result_type_mismatch():
    result = {
        "incident_type": "latency",
        "severity": "SEV-1",
        "human_approval_required": True,
        "selected_tools": ["get_service_health", "get_active_alerts"],
        "final_response": "",
    }
    expected = {
        "expected_incident_type": "deployment_regression",
        "expected_severity": "SEV-1",
        "expected_human_approval_required": True,
        "expected_tools": ["get_service_health"],
        "expected_keywords": [],
    }

    scores = score_result(result, expected)

    assert scores["incident_type_match"] is False
    assert scores["severity_match"] is True
    assert scores["approval_match"] is True


def test_score_result_tools_subset_match():
    result = {
        "incident_type": "latency",
        "severity": "SEV-3",
        "human_approval_required": False,
        "selected_tools": [
            "get_service_health",
            "get_active_alerts",
            "get_dependency_status",
        ],
        "final_response": "",
    }
    expected = {
        "expected_incident_type": "latency",
        "expected_severity": "SEV-3",
        "expected_human_approval_required": False,
        "expected_tools": ["get_service_health", "get_dependency_status"],
        "expected_keywords": [],
    }

    scores = score_result(result, expected)

    assert scores["tools_match"] is True


def test_score_result_tools_missing():
    result = {
        "incident_type": "latency",
        "severity": "SEV-3",
        "human_approval_required": False,
        "selected_tools": ["get_service_health", "get_active_alerts"],
        "final_response": "",
    }
    expected = {
        "expected_incident_type": "latency",
        "expected_severity": "SEV-3",
        "expected_human_approval_required": False,
        "expected_tools": ["get_dependency_status"],
        "expected_keywords": [],
    }

    scores = score_result(result, expected)

    assert scores["tools_match"] is False


def test_score_result_keyword_coverage_fractional():
    result = {
        "incident_type": "dependency",
        "severity": "SEV-2",
        "human_approval_required": False,
        "selected_tools": [],
        "final_response": "Upstream dependency outage affecting payment gateway.",
    }
    expected = {
        "expected_incident_type": "dependency",
        "expected_severity": "SEV-2",
        "expected_human_approval_required": False,
        "expected_tools": [],
        "expected_keywords": ["dependency", "rollback"],
    }

    scores = score_result(result, expected)

    assert scores["keyword_coverage"] == 0.5


def test_score_result_empty_keywords_returns_full_coverage():
    result = {
        "incident_type": "unknown",
        "severity": "SEV-4",
        "human_approval_required": False,
        "selected_tools": [],
        "final_response": "No actionable issue.",
    }
    expected = {
        "expected_incident_type": "unknown",
        "expected_severity": "SEV-4",
        "expected_human_approval_required": False,
        "expected_tools": [],
        "expected_keywords": [],
    }

    scores = score_result(result, expected)

    assert scores["keyword_coverage"] == 1.0
