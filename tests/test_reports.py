"""Звіти за записами. Тести перевіряють відповідь ендпойнта на непорожньому
сховищі: тест з патча очищав сховище і перевіряв порожній список, тому був
зеленим за будь-якої реалізації експорту."""

import csv
import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean(tmp_path, monkeypatch):
    # Експорт лишає копію в теці exports відносно робочого каталогу: тести
    # пишуть її у тимчасовий каталог, а не в репозиторій.
    monkeypatch.chdir(tmp_path)
    storage.clear()


def test_summary_counts_statuses():
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item():
    client.post("/items", json={"title": "Продукти"})
    client.post("/items", json={"title": "Заявка, з комою"})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    rows = list(csv.reader(io.StringIO(response.text)))
    assert rows[0] == ["id", "title", "status", "created_at"]
    assert [row[1] for row in rows[1:]] == ["Продукти", "Заявка, з комою"]


@pytest.mark.parametrize(
    "filename", ["../outside.csv", "../../outside.csv", "/tmp/outside.csv", "sub/inner.csv", ".csv"]
)
def test_export_filename_cannot_leave_the_export_directory(tmp_path, filename):
    client.post("/items", json={"title": "Продукти"})

    response = client.get("/reports/export.csv", params={"filename": filename})

    assert response.status_code == 422
    written = {p for p in tmp_path.rglob("*") if p.is_file()}
    assert written == set()


def test_export_keeps_a_copy_under_a_plain_name(tmp_path):
    client.post("/items", json={"title": "Продукти"})

    response = client.get("/reports/export.csv", params={"filename": "december.csv"})

    assert response.status_code == 200
    with open(tmp_path / "exports" / "december.csv", encoding="utf-8", newline="") as copy:
        assert copy.read() == response.text
