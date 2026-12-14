from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app, log_requests
from app.metrics import Metrics, metrics, percentile


def setup_function():
    metrics.reset()


def test_every_request_is_counted_by_status_code():
    client = TestClient(app)
    client.get("/health")
    client.get("/items/987654")
    client.post("/items", json={"title": ""})

    snapshot = client.get("/metrics").json()

    assert snapshot["requests_total"] == 3
    assert snapshot["errors_total"] == 0
    assert snapshot["status_codes"] == {"200": 1, "404": 1, "422": 1}
    assert snapshot["duration_ms_p95"] > 0


def test_crash_inside_endpoint_counts_as_error():
    broken = FastAPI()
    broken.middleware("http")(log_requests)

    @broken.get("/boom")
    def boom():
        raise RuntimeError("щось зламалось")

    TestClient(broken, raise_server_exceptions=False).get("/boom")

    snapshot = metrics.snapshot()
    assert snapshot["errors_total"] == 1
    assert snapshot["status_codes"] == {"500": 1}


def test_client_errors_are_not_service_errors():
    counters = Metrics()
    counters.record(404, 1.0)
    counters.record(503, 1.0)

    assert counters.snapshot()["errors_total"] == 1


def test_p95_shows_the_tail_that_the_mean_hides():
    durations = [10.0] * 90 + [2000.0] * 10

    assert percentile(durations, 95) == 2000.0
    assert percentile([], 95) == 0.0
