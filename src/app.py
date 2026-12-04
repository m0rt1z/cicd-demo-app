"""
HTTP wrapper around src.calculator for the local CI/CD lab.

Endpoints (GET only):
- /health -> 200 {"status": "ok"}
- /add?a=2&b=3 -> 200 {"a": 2, "b": 3, "result": 5}
- /subtract, /multiply, /divide work the same way
- invalid or missing numbers -> 400 {"error": "..."}
- unknown path -> 404 {"error": "..."}

Routing is a plain function so unit tests can cover it without a running
server; the server itself is only started by main().
"""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from src.calculator import add, divide, multiply, subtract

HOST = "0.0.0.0"
PORT = 8080

OPERATIONS = {
    "/add": add,
    "/subtract": subtract,
    "/multiply": multiply,
    "/divide": divide,
}


def _number(params, name):
    values = params.get(name)
    if not values:
        raise ValueError("missing parameter '%s'" % name)
    try:
        return float(values[0])
    except ValueError:
        raise ValueError("parameter '%s' is not a number" % name)


def _normalize(value):
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def route(path):
    """Return (status_code, payload) for a GET request path."""
    parsed = urlparse(path)

    if parsed.path == "/health":
        return 200, {"status": "ok"}

    operation = OPERATIONS.get(parsed.path)
    if operation is None:
        return 404, {"error": "unknown path '%s'" % parsed.path}

    params = parse_qs(parsed.query)
    try:
        first = _number(params, "a")
        second = _number(params, "b")
        result = operation(first, second)
    except ValueError as error:
        return 400, {"error": str(error)}
    except ZeroDivisionError:
        return 400, {"error": "division by zero"}

    return 200, {
        "a": _normalize(first),
        "b": _normalize(second),
        "result": _normalize(result),
    }


class CalculatorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, payload = route(self.path)
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass


def build_server(host=HOST, port=PORT):
    return ThreadingHTTPServer((host, port), CalculatorHandler)


def main():
    port = int(os.environ.get("PORT", PORT))
    server = build_server(HOST, port)
    print("calculator app listening on %s:%d" % (HOST, port), flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
