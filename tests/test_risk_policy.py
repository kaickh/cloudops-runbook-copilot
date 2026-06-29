from app.nodes.risk import assess_risk


def test_sev1_requires_approval():
    result = assess_risk(
        {
            "severity": "SEV-1",
            "environment": "prod",
            "incident_type": "latency",
            "confidence": 0.9,
        }
    )
    assert result["risk_level"] == "high"
    assert result["human_approval_required"] is True


def test_prod_deployment_regression_requires_approval():
    result = assess_risk(
        {
            "severity": "SEV-2",
            "environment": "prod",
            "incident_type": "deployment_regression",
            "confidence": 0.9,
        }
    )
    assert result["risk_level"] == "high"
    assert result["human_approval_required"] is True


def test_low_confidence_requires_approval():
    result = assess_risk(
        {
            "severity": "SEV-3",
            "environment": "dev",
            "incident_type": "latency",
            "confidence": 0.5,
        }
    )
    assert result["risk_level"] == "high"
    assert result["human_approval_required"] is True


def test_benign_sev4_non_prod_no_approval():
    result = assess_risk(
        {
            "severity": "SEV-4",
            "environment": "dev",
            "incident_type": "latency",
            "confidence": 0.9,
        }
    )
    assert result["risk_level"] == "low"
    assert result["human_approval_required"] is False


def test_prod_non_high_risk_type_is_medium():
    result = assess_risk(
        {
            "severity": "SEV-3",
            "environment": "prod",
            "incident_type": "latency",
            "confidence": 0.9,
        }
    )
    assert result["risk_level"] == "medium"
    assert result["human_approval_required"] is False
