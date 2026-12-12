import pytest
from fastapi.testclient import TestClient

import app as app_module

client = TestClient(app_module.app)


@pytest.fixture(autouse=True)
def secret(monkeypatch):
    monkeypatch.setenv("SERVICE_SECRET", "test-secret")


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_index_page():
    r = client.get("/")
    assert r.status_code == 200
    assert "AI Lead Classifier" in r.text


def test_classify_requires_key():
    r = client.post("/classify", json={"message": "Потрібна CRM"})
    assert r.status_code == 401


def test_classify_rejects_short_message():
    r = client.post("/classify", json={"message": "a"}, headers={"X-API-Key": "test-secret"})
    assert r.status_code == 422


def test_classify_ok(monkeypatch):
    monkeypatch.setattr(app_module, "classify_lead", lambda m: {"classification": "hot", "reason": "бюджет і терміни"})
    r = client.post("/classify", json={"message": "Купимо CRM завтра"}, headers={"X-API-Key": "test-secret"})
    assert r.status_code == 200
    assert r.json()["classification"] == "hot"


def test_classify_bad_model_output(monkeypatch):
    def boom(m):
        raise ValueError("bad format")
    monkeypatch.setattr(app_module, "classify_lead", boom)
    r = client.post("/classify", json={"message": "Купимо CRM завтра"}, headers={"X-API-Key": "test-secret"})
    assert r.status_code == 502


def test_thinking_block_is_ignored(monkeypatch):
    """Модель може почати відповідь із блоку thinking: беремо лише текст."""
    from types import SimpleNamespace

    import classifier

    reply = SimpleNamespace(content=[
        SimpleNamespace(type="thinking"),
        SimpleNamespace(type="text", text='{"classification": "warm", "reason": "тест"}'),
    ])
    monkeypatch.setattr(classifier.client.messages, "create", lambda **kw: reply)
    assert classifier.classify_lead("Цікавить ціна")["classification"] == "warm"
