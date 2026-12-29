import pytest


pytestmark = pytest.mark.api


def test_list_products_returns_seeded_catalog(client):
    response = client.get("/products")

    assert response.status_code == 200
    products = response.json()
    assert len(products) == 3
    assert products[0] == {
        "id": 1,
        "name": "Clavier mécanique",
        "price": 79.99,
        "stock": 12,
    }


def test_product_search_is_case_insensitive(client):
    response = client.get("/products", params={"q": "CLAVIER"})

    assert response.status_code == 200
    assert [product["id"] for product in response.json()] == [1]


def test_unknown_product_returns_not_found(client):
    response = client.get("/products/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Produit introuvable"


def test_login_returns_bearer_token_for_demo_user(client):
    response = client.post(
        "/auth/login",
        json={"username": "alice", "password": "alice-demo"},
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_rejects_invalid_password(client):
    response = client.post(
        "/auth/login",
        json={"username": "alice", "password": "incorrect"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Identifiants invalides"
