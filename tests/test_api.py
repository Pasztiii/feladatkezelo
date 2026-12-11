import pytest

from app.main import create_app


@pytest.fixture
def client():
    return create_app().test_client()


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_version_default(client):
    assert client.get("/api/version").get_json() == {"version": "dev"}


def test_version_from_env(client, monkeypatch):
    monkeypatch.setenv("APP_VERSION", "abc123")
    assert client.get("/api/version").get_json() == {"version": "abc123"}


def test_index_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Feladatkezelő" in response.get_data(as_text=True)


def test_create_and_list(client):
    r = client.post("/api/tasks", json={"title": "Beadandó", "priority": "magas"})
    assert r.status_code == 201
    assert r.get_json()["id"] == 1
    tasks = client.get("/api/tasks").get_json()
    assert [t["title"] for t in tasks] == ["Beadandó"]


def test_create_invalid(client):
    assert client.post("/api/tasks", json={"title": ""}).status_code == 400
    assert client.post("/api/tasks", json={"title": "a", "priority": "x"}).status_code == 400


def test_create_not_json(client):
    r = client.post("/api/tasks", data="nem json", content_type="text/plain")
    assert r.status_code == 400


def test_complete_and_stats(client):
    client.post("/api/tasks", json={"title": "a"})
    assert client.post("/api/tasks/1/done").get_json()["done"] is True
    stats = client.get("/api/stats").get_json()
    assert stats["done"] == 1 and stats["completion_percent"] == 100


def test_delete(client):
    client.post("/api/tasks", json={"title": "a"})
    assert client.delete("/api/tasks/1").status_code == 204
    assert client.get("/api/tasks").get_json() == []


def test_not_found(client):
    assert client.post("/api/tasks/5/done").status_code == 404
    assert client.delete("/api/tasks/5").status_code == 404
