"""Unit tests for server helpers and HTTP endpoints."""

from __future__ import annotations

import io
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from server import ConjectureHandler, MAX_BODY_BYTES, MAX_CRT_LINES, _parse_crt_lines, _read_json_body


class _DummyHandler:
    def __init__(self, body: bytes, content_length: str | None = None) -> None:
        self.headers = {"Content-Length": str(len(body)) if content_length is None else content_length}
        self.rfile = io.BytesIO(body)


class TestServerHelpers(unittest.TestCase):
    def test_parse_crt_lines_formats(self) -> None:
        raw = "\n".join(
            [
                "2 mod 3",
                "x ≡ 3 (mod 5)",
                "x = -1 mod 7",
                "4, 11",
            ]
        )
        self.assertEqual(_parse_crt_lines(raw), [(2, 3), (3, 5), (-1, 7), (4, 11)])

    def test_parse_crt_lines_rejects_bad_and_too_many(self) -> None:
        with self.assertRaises(ValueError):
            _parse_crt_lines("not a congruence")
        with self.assertRaises(ValueError):
            _parse_crt_lines("\n".join("1 mod 2" for _ in range(MAX_CRT_LINES + 1)))

    def test_read_json_body_bounds(self) -> None:
        self.assertEqual(_read_json_body(_DummyHandler(b'{"a": 1}')), {"a": 1})
        with self.assertRaises(ValueError):
            _read_json_body(_DummyHandler(b"", content_length="abc"))
        with self.assertRaises(ValueError):
            _read_json_body(_DummyHandler(b"", content_length="-5"))
        with self.assertRaises(ValueError):
            _read_json_body(_DummyHandler(b"", content_length=str(MAX_BODY_BYTES + 1)))


class TestServerEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), ConjectureHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def _post(self, path: str, payload: dict) -> tuple[int, dict]:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            with err:
                return err.code, json.loads(err.read().decode("utf-8"))

    def _get(self, path: str) -> tuple[int, dict]:
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_fermat_preview_preserves_exact_big_int_as_string(self) -> None:
        status, data = self._get("/api/sequences")
        self.assertEqual(status, 200)
        fermat = next(s for s in data["sequences"] if s["id"] == "fermat")
        self.assertEqual(fermat["preview"][6], "18446744073709551617")
        self.assertIsInstance(fermat["preview"][6], str)

    def test_compare_aligns_indices(self) -> None:
        status, data = self._post(
            "/api/compare",
            {"seq_a": "carmichael", "seq_b": "totient", "length": 20, "include_refuted": False},
        )
        self.assertEqual(status, 200)
        self.assertEqual(data["start_index"], 1)
        self.assertEqual(data["indices"][0], 1)
        stmts = [c["statement"] for c in data["conjectures"]]
        self.assertIn("carmichael(n) divides totient(n) (n = 1..20)", stmts)

    def test_analyze_primes_domain_preserves_true_indices(self) -> None:
        status, data = self._post(
            "/api/analyze",
            {"input": "totient", "domain": "primes", "length": 40, "include_refuted": False},
        )
        self.assertEqual(status, 200)
        self.assertEqual(data["indices"][:4], [2, 3, 5, 7])
        stmts = [c["statement"] for c in data["conjectures"]]
        self.assertIn("totient [primes](n) = n - 1", stmts)

    def test_custom_fibonacci_endpoint(self) -> None:
        status, data = self._post(
            "/api/analyze",
            {"input": "0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89", "name": "F", "start_index": 0},
        )
        self.assertEqual(status, 200)
        stmts = [c["statement"] for c in data["conjectures"]]
        self.assertIn("F(n) = F(n-1) + F(n-2)", stmts)
        self.assertIn("G(x) = x / (1 - x - x^2)", stmts)

    def test_crt_endpoint_accepts_formatted_output(self) -> None:
        status, data = self._post(
            "/api/number-theory/crt",
            {"congruences": "x ≡ 2 (mod 3)\nx ≡ 3 (mod 5)\nx ≡ 2 (mod 7)"},
        )
        self.assertEqual(status, 200)
        self.assertTrue(data["solvable"])
        self.assertEqual(data["solution"], 23)

    def test_modular_endpoint_rejects_huge_prime(self) -> None:
        status, data = self._post("/api/number-theory/modular", {"p": 100003, "a": 2})
        self.assertEqual(status, 400)
        self.assertIn("error", data)


if __name__ == "__main__":
    unittest.main()
