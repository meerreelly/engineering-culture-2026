"""Опис витрати має верхню межу, як і назва.

Без межі один запит з описом на кілька мегабайтів лягає в пам'ять процесу, а
кілька таких запитів кладуть сервіс разом з усіма записами (A06:2025).
"""

from fastapi.testclient import TestClient

from app.main import app
from app.models import DESCRIPTION_MAX_LENGTH
from app.storage import storage

client = TestClient(app)


def setup_function():
    storage.clear()


def test_description_at_the_limit_is_accepted():
    payload = {"title": "Продукти", "description": "a" * DESCRIPTION_MAX_LENGTH}

    assert client.post("/items", json=payload).status_code == 201


def test_description_over_the_limit_is_rejected_on_create():
    payload = {"title": "Продукти", "description": "a" * (DESCRIPTION_MAX_LENGTH + 1)}

    response = client.post("/items", json=payload)

    assert response.status_code == 422
    assert storage.list_all() == []


def test_description_over_the_limit_is_rejected_on_update():
    item = client.post("/items", json={"title": "Продукти", "description": "чек"}).json()

    response = client.patch(
        f"/items/{item['id']}", json={"description": "a" * (DESCRIPTION_MAX_LENGTH + 1)}
    )

    assert response.status_code == 422
    assert client.get(f"/items/{item['id']}").json()["description"] == "чек"
