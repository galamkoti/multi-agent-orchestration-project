
import pytest
from fastapi.testclient import TestClient

from backend.main import app
from config.settings import settings


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def api_headers():
    return {
        "X-API-Key": settings.RMG_API_KEY.get_secret_value()
    }


def test_health_check_healthy(client, monkeypatch):
    monkeypatch.setattr(
        "backend.main.test_db_connection",
        lambda: True
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_health_check_degraded(client, monkeypatch):
    monkeypatch.setattr(
        "backend.main.test_db_connection",
        lambda: False
    )

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "degraded"


def test_query_without_api_key(client):
    response = client.post(
        "/api/v1/query",
        json={"user_query": "Find Python developers"}
    )

    assert response.status_code == 401


def test_query_with_invalid_api_key(client):
    response = client.post(
        "/api/v1/query",
        headers={"X-API-Key": "invalid-key"},
        json={"user_query": "Find Python developers"}
    )

    assert response.status_code == 401


def test_query_with_invalid_body(client, api_headers):
    response = client.post(
        "/api/v1/query",
        headers=api_headers,
        json={"user_query": "   "}
    )

    assert response.status_code == 422


def test_successful_query(client, api_headers, monkeypatch):
    fake_result = {
        "query_criteria": {
            "intent": "associate_search"
        },
        "execution_status": "success",
        "associates": [
            {
                "associate_id": 1,
                "name": "Test Associate"
            }
        ]
    }

    monkeypatch.setattr(
        "backend.main.rmg_app.invoke",
        lambda state: fake_result
    )

    response = client.post(
        "/api/v1/query",
        headers=api_headers,
        json={"user_query": "Find Python developers"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["intent"] == "associate_search"
    assert len(response.json()["associates"]) == 1
    assert "X-Request-ID" in response.headers


def test_query_internal_error(client, api_headers, monkeypatch):
    def raise_error(state):
        raise RuntimeError("Simulated internal failure")

    monkeypatch.setattr(
        "backend.main.rmg_app.invoke",
        raise_error
    )

    response = client.post(
        "/api/v1/query",
        headers=api_headers,
        json={"user_query": "Find Python developers"}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Unable to process your request at this time."
    )
    assert "X-Request-ID" in response.headers
