from app.nodes.classify import _clamp_confidence, _coerce


def test_coerce_valid_incident_type_passes_through():
    assert _coerce("latency", {"latency", "unknown"}, "unknown") == "latency"


def test_coerce_invalid_incident_type_falls_back():
    assert _coerce("fire", {"latency", "unknown"}, "unknown") == "unknown"


def test_coerce_case_insensitive():
    assert _coerce("Latency", {"latency", "unknown"}, "unknown") == "latency"
    assert _coerce("sev-2", {"SEV-2", "unknown"}, "unknown") == "SEV-2"


def test_clamp_confidence_within_range():
    assert _clamp_confidence(0.5) == 0.5


def test_clamp_confidence_clamps_high():
    assert _clamp_confidence(1.5) == 1.0


def test_clamp_confidence_clamps_low():
    assert _clamp_confidence(-0.2) == 0.0
