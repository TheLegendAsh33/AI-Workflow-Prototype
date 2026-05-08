from fastapi.testclient import TestClient

from app.main import create_app


def test_health_endpoint_returns_service_status() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["app_name"] == "AI Workflow Assistant"
    assert payload["status"] in {"healthy", "degraded"}
