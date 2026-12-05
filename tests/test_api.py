from fastapi.testclient import TestClient

from voxguard.api.main import create_app


def test_health_endpoint(tmp_path):
    app = create_app(str(tmp_path / "api.db"))
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_audit_endpoint(tmp_path):
    app = create_app(str(tmp_path / "api.db"))
    client = TestClient(app)

    payload = {
        "call_id": "API001",
        "agent_id": "AGENT001",
        "started_at": "2026-12-05T10:00:00Z",
        "events": [
            {
                "event_id": "E001",
                "call_id": "API001",
                "event_type": "call_started",
                "speaker": "system"
            },
            {
                "event_id": "E002",
                "call_id": "API001",
                "event_type": "agent_response",
                "speaker": "agent",
                "content": "Hello! How can I help you?"
            }
        ]
    }

    response = client.post("/audit", json=payload)

    assert response.status_code == 200
    assert response.json()["status"] == "audited"
    assert response.json()["report"]["risk"]["total_violations"] == 0


def test_audit_rejects_mixed_call_ids(tmp_path):
    app = create_app(str(tmp_path / "api.db"))
    client = TestClient(app)

    payload = {
        "call_id": "API001",
        "agent_id": "AGENT001",
        "started_at": "2026-12-05T10:00:00Z",
        "events": [
            {
                "event_id": "E001",
                "call_id": "API001",
                "event_type": "call_started"
            },
            {
                "event_id": "E002",
                "call_id": "API002",
                "event_type": "agent_response",
                "content": "Hello"
            }
        ]
    }

    response = client.post("/audit", json=payload)

    assert response.status_code == 400


def test_audit_logs_endpoint(tmp_path):
    app = create_app(str(tmp_path / "api.db"))
    client = TestClient(app)

    payload = {
        "call_id": "API002",
        "agent_id": "AGENT001",
        "started_at": "2026-12-05T10:00:00Z",
        "events": [
            {
                "event_id": "E003",
                "call_id": "API002",
                "event_type": "call_started"
            }
        ]
    }

    client.post("/audit", json=payload)

    response = client.get("/audit/logs/API002")

    assert response.status_code == 200
    assert response.json()["call_id"] == "API002"
    assert len(response.json()["logs"]) == 1