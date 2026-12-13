from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_delete_returns_204_and_removes_expense_from_list():
    storage.clear()
    item_id = client.post("/items", json={"title": "Квитки на потяг"}).json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert all(item["id"] != item_id for item in client.get("/items").json())


def test_second_delete_of_same_id_returns_404():
    storage.clear()
    item_id = client.post("/items", json={"title": "Квитки на потяг"}).json()["id"]
    client.delete(f"/items/{item_id}")

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 404
