"""Рядок логу на кожен запит: формат, рівень, request_id і падіння ендпойнта."""

import io
import json
import logging
from datetime import datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.logs import JsonFormatter, logger
from app.main import app, log_requests

REQUEST_FIELDS = {"ts", "level", "event", "request_id", "method", "path", "status", "duration_ms"}


@pytest.fixture
def log_lines():
    """Перехоплює те, що логер пише, і віддає це як список розібраних рядків JSON."""
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    try:
        yield lambda: [json.loads(line) for line in stream.getvalue().splitlines()]
    finally:
        logger.removeHandler(handler)


def requests_only(lines):
    return [line for line in lines if line["event"] == "request"]


def test_each_request_is_one_json_line_with_all_fields(log_lines):
    client = TestClient(app)

    response = client.get("/health")

    [line] = requests_only(log_lines())
    assert REQUEST_FIELDS <= set(line)
    assert line["method"] == "GET"
    assert line["path"] == "/health"
    assert line["status"] == 200
    assert line["level"] == "info"
    assert datetime.fromisoformat(line["ts"]).tzinfo is not None
    assert line["request_id"] == response.headers["X-Request-ID"]


def test_request_ids_differ_between_requests(log_lines):
    client = TestClient(app)

    client.get("/health")
    client.get("/health")

    first, second = requests_only(log_lines())
    assert first["request_id"] != second["request_id"]


@pytest.mark.parametrize(
    ("method", "path", "body", "status"),
    [("GET", "/items/987654", None, 404), ("POST", "/items", {"title": ""}, 422)],
)
def test_client_errors_are_warnings(log_lines, method, path, body, status):
    client = TestClient(app)

    client.request(method, path, json=body)

    [line] = requests_only(log_lines())
    assert line["status"] == status
    assert line["level"] == "warning"


def test_item_created_carries_request_id_of_its_request(log_lines):
    client = TestClient(app)

    response = client.post("/items", json={"title": "Продукти"})

    created = [line for line in log_lines() if line["event"] == "item.created"]
    assert created[0]["request_id"] == response.headers["X-Request-ID"]
    assert created[0]["item_id"] == response.json()["id"]


def test_crash_inside_endpoint_is_logged_as_error_and_reraised(log_lines):
    broken = FastAPI()
    broken.middleware("http")(log_requests)

    @broken.get("/boom")
    def boom():
        raise RuntimeError("щось зламалось")

    client = TestClient(broken, raise_server_exceptions=False)

    response = client.get("/boom")

    assert response.status_code == 500
    [line] = requests_only(log_lines())
    assert line["status"] == 500
    assert line["level"] == "error"
    assert line["error"] == "RuntimeError"
    assert line["path"] == "/boom"
