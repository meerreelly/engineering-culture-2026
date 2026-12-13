from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _create_expense() -> int:
    created = client.post(
        "/items",
        json={"title": "Оренда за березень", "description": "Ділимо на трьох"},
    )
    return created.json()["id"]


def test_patch_changes_only_passed_fields():
    storage.clear()
    item_id = _create_expense()

    response = client.patch(f"/items/{item_id}", json={"status": "in_progress"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "in_progress"
    assert body["title"] == "Оренда за березень"
    assert body["description"] == "Ділимо на трьох"


def test_patch_result_is_visible_on_read():
    storage.clear()
    item_id = _create_expense()

    client.patch(f"/items/{item_id}", json={"title": "Оренда за квітень"})

    assert client.get(f"/items/{item_id}").json()["title"] == "Оренда за квітень"


def test_patch_unknown_id_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})

    assert response.status_code == 200  # навмисно зламано


def test_patch_unknown_status_returns_422():
    storage.clear()
    item_id = _create_expense()

    response = client.patch(f"/items/{item_id}", json={"status": "paid"})

    assert response.status_code == 422
