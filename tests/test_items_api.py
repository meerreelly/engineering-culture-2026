"""Інтеграційні тести ендпойнтів витрат: запит у сервіс і відповідь із нього."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_reading_unknown_expense_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Запис не знайдено"


def test_expense_with_empty_title_is_rejected():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_new_expense_starts_with_status_new():
    storage.clear()

    response = client.post("/items", json={"title": "Комунальні за листопад"})

    assert response.status_code == 201
    assert response.json()["status"] == "new"


def test_expense_with_unknown_status_is_rejected():
    storage.clear()

    response = client.post("/items", json={"title": "Таксі", "status": "paid"})

    assert response.status_code == 422
