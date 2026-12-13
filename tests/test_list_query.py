from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_unknown_status_is_rejected_with_explanation():
    storage.clear()

    response = client.get("/items?status=paid")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "status"]


def test_filter_and_newest_first_sort_work_together():
    storage.clear()
    client.post("/items", json={"title": "Оренда", "status": "new"})
    client.post("/items", json={"title": "Продукти", "status": "done"})
    client.post("/items", json={"title": "Інтернет", "status": "new"})

    titles = [item["title"] for item in client.get("/items?status=new&sort=-created_at").json()]

    assert titles == ["Інтернет", "Оренда"]
