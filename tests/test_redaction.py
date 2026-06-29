from app.nodes.redact import redact_sensitive_data, redact_text


def test_redacts_email():
    text = "Contact john.doe@acme.com for details"
    result = redact_text(text)
    assert "[EMAIL]" in result
    assert "john.doe@acme.com" not in result


def test_redacts_phone():
    text = "Call support at (555) 123-4567"
    result = redact_text(text)
    assert "[PHONE]" in result
    assert "555" not in result or "[PHONE]" in result
    assert "123-4567" not in result


def test_redacts_bearer_token():
    text = "Auth header: Bearer eyJhbGciOiJIUzI1NiJ9.abc123"
    result = redact_text(text)
    assert "[BEARER_TOKEN]" in result
    assert "Bearer eyJ" not in result


def test_redacts_aws_access_key():
    key = "AKIAIOSFODNN7EXAMPLE"
    text = f"Key leaked: {key} in logs"
    result = redact_text(text)
    assert "[AWS_ACCESS_KEY]" in result
    assert key not in result


def test_redacts_database_url():
    url = "postgres://admin:secretpass@db.example.com/prod"
    text = f"Connection string: {url}"
    result = redact_text(text)
    assert "[DATABASE_URL]" in result
    assert "secretpass" not in result
    assert url not in result


def test_redacts_generic_secret():
    secret = "sk-live-abc123def456ghi789"
    text = f"API token {secret} exposed"
    result = redact_text(text)
    assert "[GENERIC_SECRET]" in result
    assert secret not in result


def test_redacts_multiple_secrets():
    text = (
        "User john@acme.com hit errors; token sk-live-abc123def456ghi789 "
        "payments down after deploy"
    )
    result = redact_sensitive_data({"incident_text": text})
    redacted = result["redacted_text"]
    assert "john@acme.com" not in redacted
    assert "sk-live-abc123def456ghi789" not in redacted
    assert "[EMAIL]" in redacted
    assert "[GENERIC_SECRET]" in redacted


def test_benign_text_passes_through():
    text = "Payments API returning 503 errors after deploy"
    assert redact_text(text) == text
