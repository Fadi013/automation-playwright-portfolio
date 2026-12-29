import pytest
from fastapi.testclient import TestClient

from api.app.main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(tmp_path / "test-shop.db")
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def alice_token(client) -> str:
    response = client.post(
        "/auth/login",
        json={"username": "alice", "password": "alice-demo"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def bob_token(client) -> str:
    response = client.post(
        "/auth/login",
        json={"username": "bob", "password": "bob-demo"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]
