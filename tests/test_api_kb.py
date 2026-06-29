from fastapi.testclient import TestClient

from app.api import app
from app.rag import runbooks as kb

client = TestClient(app)

_META = {
    "slug": "demo",
    "title": "Demo",
    "origin": "uploaded",
    "source_type": "curated_runbook",
    "bytes": 42,
    "modified_at": "2026-01-01T00:00:00+00:00",
}


def test_list_runbooks(monkeypatch):
    monkeypatch.setattr(kb, "list_runbooks", lambda: [_META])
    res = client.get("/runbooks")
    assert res.status_code == 200
    assert res.json()[0]["slug"] == "demo"


def test_create_runbook_ok(monkeypatch):
    monkeypatch.setattr(kb, "save_runbook", lambda title, content: _META)
    res = client.post("/runbooks", json={"title": "Demo", "content": "body"})
    assert res.status_code == 200
    assert res.json()["origin"] == "uploaded"


def test_create_runbook_rejects_empty_title():
    res = client.post("/runbooks", json={"title": "", "content": "body"})
    assert res.status_code == 422


def test_upload_rejects_non_utf8():
    files = {"file": ("bad.md", b"\xff\xfe\x00binary", "text/markdown")}
    res = client.post("/runbooks/upload", files=files)
    assert res.status_code == 400


def test_delete_runbook_not_found_maps_to_404(monkeypatch):
    def raise_not_found(slug):
        raise kb.RunbookNotFoundError("nope")

    monkeypatch.setattr(kb, "delete_runbook", raise_not_found)
    res = client.delete("/runbooks/missing")
    assert res.status_code == 404
    assert res.json()["detail"] == "nope"


def test_delete_seed_runbook_maps_to_400(monkeypatch):
    def raise_validation(slug):
        raise kb.RunbookValidationError("seed is read-only")

    monkeypatch.setattr(kb, "delete_runbook", raise_validation)
    res = client.delete("/runbooks/incident-severity-policy")
    assert res.status_code == 400


def test_save_research_note_ok(monkeypatch):
    note_meta = {**_META, "source_type": "research_note", "origin": "research_note"}
    monkeypatch.setattr(
        kb, "save_research_note", lambda *a, **k: note_meta
    )
    res = client.post(
        "/research/notes",
        json={"title": "Note", "content": "body", "origin_urls": ["https://a"]},
    )
    assert res.status_code == 200
    assert res.json()["source_type"] == "research_note"


def test_promote_ok(monkeypatch):
    monkeypatch.setattr(kb, "promote_note", lambda slug, title, content: _META)
    res = client.post(
        "/runbooks/promote",
        json={"slug": "note", "title": "Reviewed", "content": "# Reviewed\n\nx"},
    )
    assert res.status_code == 200


def test_triage_rejects_too_short_incident():
    res = client.post("/triage", json={"incident_text": "short", "environment": "prod"})
    assert res.status_code == 422


def test_triage_rejects_invalid_environment():
    res = client.post(
        "/triage",
        json={"incident_text": "a valid long incident description", "environment": "bogus"},
    )
    assert res.status_code == 422
