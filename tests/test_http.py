"""
Unit tests for the HTTP layer.

The route() tests need no server at all. The end-to-end tests start a
short-lived server on an ephemeral port inside the test itself, so nothing
has to be launched manually in the background.
"""

import json
import threading
import unittest
from http.client import HTTPConnection

from src.app import build_server, route


class TestRouteLogic(unittest.TestCase):
    def test_health(self):
        status, payload = route("/health")
        self.assertEqual(status, 200)
        self.assertEqual(payload, {"status": "ok"})

    def test_add_returns_sum(self):
        status, payload = route("/add?a=2&b=3")
        self.assertEqual(status, 200)
        self.assertEqual(payload["result"], 5)

    def test_non_numeric_argument_is_bad_request(self):
        status, payload = route("/add?a=two&b=3")
        self.assertEqual(status, 400)
        self.assertIn("error", payload)

    def test_missing_argument_is_bad_request(self):
        self.assertEqual(route("/add?a=1")[0], 400)

    def test_division_by_zero_is_bad_request(self):
        self.assertEqual(route("/divide?a=1&b=0")[0], 400)

    def test_unknown_path_is_not_found(self):
        self.assertEqual(route("/unknown")[0], 404)


class TestServerEndToEnd(unittest.TestCase):
    def setUp(self):
        self.server = build_server("127.0.0.1", 0)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.daemon = True
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def get(self, path):
        connection = HTTPConnection("127.0.0.1", self.port, timeout=5)
        connection.request("GET", path)
        response = connection.getresponse()
        body = json.loads(response.read().decode("utf-8"))
        connection.close()
        return response.status, body

    def test_health_endpoint(self):
        status, body = self.get("/health")
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")

    def test_add_endpoint(self):
        status, body = self.get("/add?a=2&b=3")
        self.assertEqual(status, 200)
        self.assertEqual(body["result"], 5)


if __name__ == "__main__":
    unittest.main()
