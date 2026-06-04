from fastapi.testclient import TestClient

from app import main
from app.storage import Storage


def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "storage", Storage(db_path=tmp_path / "api.db"))
    return TestClient(main.app)


def test_health_ok(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    resp = c.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_post_and_list_reading(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    payload = {"device_id": "g1", "sensor": "temperature", "value": 24.0, "unit": "C"}
    created = c.post("/api/readings", json=payload)
    assert created.status_code == 201
    body = created.json()
    assert body["id"] == 1 and body["alert"] is False

    listed = c.get("/api/readings").json()
    assert len(listed) == 1 and listed[0]["value"] == 24.0


def test_out_of_range_reading_is_alert(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    c.post("/api/readings", json={"device_id": "g1", "sensor": "temperature", "value": 50.0, "unit": "C"})
    alerts = c.get("/api/alerts").json()
    assert len(alerts) == 1 and alerts[0]["value"] == 50.0


def test_stats_endpoint(tmp_path, monkeypatch):
    c = client(tmp_path, monkeypatch)
    for v in (10.0, 30.0):
        c.post("/api/readings", json={"device_id": "g1", "sensor": "humidity", "value": v, "unit": "%"})
    stats = c.get("/api/stats").json()
    assert stats[0]["sensor"] == "humidity"
    assert stats[0]["count"] == 2
