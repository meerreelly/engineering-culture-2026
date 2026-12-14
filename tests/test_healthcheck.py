"""tools/healthcheck.py: 0 на живому сервісі, ненуль на хворому і мертвому."""

import importlib.util
import socket
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "healthcheck.py"
spec = importlib.util.spec_from_file_location("healthcheck", SCRIPT)
healthcheck = importlib.util.module_from_spec(spec)
spec.loader.exec_module(healthcheck)


def serve(status: int):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(status if self.path == "/health" else 404)
            self.end_headers()

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


@pytest.mark.parametrize(("status", "expected"), [(200, 0), (503, 1)])
def test_exit_code_follows_health_status(status, expected):
    server = serve(status)
    try:
        code, _ = healthcheck.check(f"http://127.0.0.1:{server.server_port}", timeout=2)
    finally:
        server.shutdown()

    assert code == expected


def test_dead_port_is_unreachable():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    code, message = healthcheck.check(f"http://127.0.0.1:{port}", timeout=2)

    assert code == healthcheck.UNREACHABLE
    assert "не відповідає" in message
