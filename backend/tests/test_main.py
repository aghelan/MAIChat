import sys
from pathlib import Path

from fastapi.testclient import TestClient

# Add backend root directory to Python path
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from main import app  # noqa: E402

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["message"] == "MAIChat backend is running"


def test_empty_message_validation():
    payload = {
        "session_id": "test-session",
        "message": ""
    }

    response = client.post("/chat/stream", json=payload)

    assert response.status_code in [400, 422]


def test_clear_chat_endpoint():
    session_id = "test-session"

    response = client.delete(f"/chat/{session_id}")

    assert response.status_code == 200
    assert response.json()["status"] == "success"


def test_chat_stream_endpoint_structure_only():
    payload = {
        "session_id": "test-session",
        "message": "Hello MAIChat, respond briefly."
    }

    response = client.post("/chat/stream", json=payload)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert response.text is not None