"""Пошук витрати за словом з назви: GET /items?q=... (issue #3)."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def expenses():
    storage.clear()
    client.post("/items", json={"title": "Оренда за березень"})
    client.post("/items", json={"title": "Квитки на потяг"})
    client.post("/items", json={"title": "ОРЕНДА за квітень", "status": "done"})
    client.post("/items", json={"title": "Продукти", "description": "оренда тут не в назві"})


def titles(response):
    assert response.status_code == 200
    return [item["title"] for item in response.json()]


@pytest.mark.parametrize("word", ["оренда", "Оренда", "ОРЕНДА", "оРеНдА"])
def test_search_ignores_case(word):
    assert titles(client.get("/items", params={"q": word})) == [
        "Оренда за березень",
        "ОРЕНДА за квітень",
    ]


def test_search_looks_only_at_the_title():
    assert "Продукти" not in titles(client.get("/items", params={"q": "оренда"}))


def test_search_works_together_with_status_filter():
    response = client.get("/items", params={"q": "оренда", "status": "new"})

    assert titles(response) == ["Оренда за березень"]


@pytest.mark.parametrize("q", ["", "   "])
def test_empty_query_returns_the_same_list_as_no_query(q):
    assert titles(client.get("/items", params={"q": q})) == titles(client.get("/items"))


def test_no_match_gives_an_empty_list():
    assert titles(client.get("/items", params={"q": "самокат"})) == []
