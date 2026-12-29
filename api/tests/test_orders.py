import pytest


pytestmark = pytest.mark.api


def test_order_requires_authentication(client):
    response = client.post(
        "/orders",
        json={"items": [{"product_id": 1, "quantity": 1}]},
    )

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_order_total_comes_from_catalog_prices(client, alice_token):
    response = client.post(
        "/orders",
        headers={"Authorization": f"Bearer {alice_token}"},
        json={
            "items": [
                {"product_id": 1, "quantity": 2},
                {"product_id": 2, "quantity": 1},
            ],
            "total": 0.01,
        },
    )

    assert response.status_code == 201
    order = response.json()
    assert order["total"] == 194.97
    assert [item["line_total"] for item in order["items"]] == [159.98, 34.99]


def test_order_rejects_invalid_quantity(client, alice_token):
    response = client.post(
        "/orders",
        headers={"Authorization": f"Bearer {alice_token}"},
        json={"items": [{"product_id": 1, "quantity": 0}]},
    )

    assert response.status_code == 422


def test_order_rejects_unknown_product_without_changing_stock(client, alice_token):
    response = client.post(
        "/orders",
        headers={"Authorization": f"Bearer {alice_token}"},
        json={"items": [{"product_id": 999, "quantity": 1}]},
    )

    assert response.status_code == 404
    assert client.get("/products/1").json()["stock"] == 12


def test_user_cannot_read_another_users_order(client, alice_token, bob_token):
    created = client.post(
        "/orders",
        headers={"Authorization": f"Bearer {alice_token}"},
        json={"items": [{"product_id": 1, "quantity": 1}]},
    )
    order_id = created.json()["id"]

    response = client.get(
        f"/orders/{order_id}",
        headers={"Authorization": f"Bearer {bob_token}"},
    )

    assert created.status_code == 201
    assert response.status_code == 403
    assert response.json()["detail"] == "Accès interdit"


def test_owner_can_read_order(client, alice_token):
    created = client.post(
        "/orders",
        headers={"Authorization": f"Bearer {alice_token}"},
        json={"items": [{"product_id": 2, "quantity": 2}]},
    )

    response = client.get(
        f"/orders/{created.json()['id']}",
        headers={"Authorization": f"Bearer {alice_token}"},
    )

    assert response.status_code == 200
    assert response.json()["total"] == 69.98
