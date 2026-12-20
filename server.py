"""Zero-dependency web server for ConjectureLab UI."""

from __future__ import annotations

import json
import mimetypes
import re
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Tuple
from urllib.parse import urlparse

from conjecture_lab.engine import ConjectureEngine
from conjecture_lab.number_theory import (
    DOMAIN_FILTERS,
    analyze_modular_lab,
    analyze_multiplicativity,
    dirichlet_convolution,
    filter_sequence_by_domain,
    solve_crt,
)
from conjecture_lab.sequences import BUILTIN_SEQUENCES, get_sequence, parse_sequence

WEB_DIR = Path(__file__).resolve().parent / "web"
MAX_BODY_BYTES = 1_048_576
MAX_CRT_LINES = 50
MAX_SAFE_JS_INT = (1 << 53) - 1
_CRT_MOD_RE = re.compile(
    r"^\s*(?:x\s*(?:=|≡)\s*)?([+-]?\d+)\s*(?:\(\s*mod\s*([+-]?\d+)\s*\)|mod\s+([+-]?\d+))\s*$",
    re.IGNORECASE,
)


def _protect_js_ints(value: Any) -> Any:
    """Convert integers outside IEEE-754 safe range to exact decimal strings for JSON."""
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return str(value) if abs(value) > MAX_SAFE_JS_INT else value
    if isinstance(value, list):
        return [_protect_js_ints(item) for item in value]
    if isinstance(value, tuple):
        return [_protect_js_ints(item) for item in value]
    if isinstance(value, dict):
        return {k: _protect_js_ints(v) for k, v in value.items()}
    return value


def _json_response(handler: BaseHTTPRequestHandler, payload: Dict[str, Any], status: int = HTTPStatus.OK) -> None:
    body = json.dumps(_protect_js_ints(payload)).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _read_json_body(handler: BaseHTTPRequestHandler) -> Dict[str, Any]:
    raw_len = handler.headers.get("Content-Length", "0")
    try:
        length = int(raw_len)
    except ValueError as exc:
        raise ValueError("Invalid Content-Length header.") from exc
    if length < 0:
        raise ValueError("Invalid Content-Length header.")
    if length > MAX_BODY_BYTES:
        raise ValueError(f"Request body exceeds maximum size of {MAX_BODY_BYTES} bytes.")
    if length == 0:
        return {}
    raw = handler.rfile.read(length).decode("utf-8")
    return json.loads(raw)


def _parse_crt_lines(raw: str) -> List[Tuple[int, int]]:
    pairs: List[Tuple[int, int]] = []
    for line in raw.splitlines():
        text = line.strip()
        if not text:
            continue
        match = _CRT_MOD_RE.match(text)
        if match:
            rem = int(match.group(1))
            mod = int(match.group(2) or match.group(3))
            pairs.append((rem, mod))
        elif "," in text:
            left, right = text.split(",", 1)
            pairs.append((int(left.strip()), int(right.strip())))
        else:
            raise ValueError(f"Could not parse congruence line '{text}'. Use format: 2 mod 3")
        if len(pairs) > MAX_CRT_LINES:
            raise ValueError(f"Too many congruences (maximum is {MAX_CRT_LINES}).")
    return pairs


class ConjectureHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        print(f"[ConjectureLab] {self.command} {self.path} -> {args[1] if len(args) > 1 else ''}")

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/sequences":
            items = []
            for key in sorted(BUILTIN_SEQUENCES):
                _, start_idx, desc = BUILTIN_SEQUENCES[key]
                sample, _ = get_sequence(key, 8)
                items.append(
                    {
                        "id": key,
                        "start_index": start_idx,
                        "description": desc,
                        "preview": sample,
                    }
                )
            domains = [{"id": k, "label": v[0]} for k, v in DOMAIN_FILTERS.items()]
            _json_response(self, {"sequences": items, "domains": domains})
            return

        if path == "/":
            path = "/index.html"

        target = (WEB_DIR / path.lstrip("/")).resolve()
        web_root = WEB_DIR.resolve()
        if not target.is_relative_to(web_root) or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return

        content_type, _ = mimetypes.guess_type(str(target))
        mime = content_type or "application/octet-stream"
        if mime.startswith("text/") or mime in ("application/json", "application/javascript"):
            mime = f"{mime}; charset=utf-8"
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        try:
            payload = _read_json_body(self)
        except (json.JSONDecodeError, UnicodeDecodeError, ValueError) as exc:
            _json_response(self, {"error": f"Invalid request: {exc}"}, HTTPStatus.BAD_REQUEST)
            return

        try:
            if parsed.path == "/api/analyze":
                self._handle_analyze(payload)
                return
            if parsed.path == "/api/compare":
                self._handle_compare(payload)
                return
            if parsed.path == "/api/number-theory/properties":
                name = str(payload.get("name", "totient")).strip().lower()
                max_n = max(10, min(80, int(payload.get("max_n", 36))))
                _json_response(self, analyze_multiplicativity(name, max_n=max_n))
                return
            if parsed.path == "/api/number-theory/convolution":
                f_name = str(payload.get("f", "totient")).strip().lower()
                g_name = str(payload.get("g", "one")).strip().lower()
                max_n = max(6, min(48, int(payload.get("max_n", 24))))
                _json_response(self, dirichlet_convolution(f_name, g_name, max_n=max_n))
                return
            if parsed.path == "/api/number-theory/modular":
                p = int(payload.get("p", 11))
                a = int(payload.get("a", 2))
                _json_response(self, analyze_modular_lab(prime_p=p, base_a=a))
                return
            if parsed.path == "/api/number-theory/crt":
                raw = str(payload.get("congruences", ""))
                pairs = _parse_crt_lines(raw)
                _json_response(self, solve_crt(pairs))
                return
            _json_response(self, {"error": "Endpoint not found"}, HTTPStatus.NOT_FOUND)
        except ValueError as exc:
            _json_response(self, {"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:  # pragma: no cover
            _json_response(self, {"error": f"Internal error: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def _handle_analyze(self, payload: Dict[str, Any]) -> None:
        raw = str(payload.get("input", "")).strip()
        if not raw:
            raise ValueError("Please choose a built-in sequence or enter comma-separated integers.")

        length = max(5, min(60, int(payload.get("length", 22))))
        train_ratio = float(payload.get("train_ratio", 0.6))
        include_refuted = bool(payload.get("include_refuted", True))
        domain = str(payload.get("domain", "all")).strip().lower()
        custom_name = str(payload.get("name", "")).strip()
        start_override = payload.get("start_index")

        if raw.lower() in BUILTIN_SEQUENCES:
            key = raw.lower()
            seq, default_start = get_sequence(key, length)
            name = custom_name or key
            start_idx = default_start if start_override in (None, "") else int(start_override)
            mode = "builtin"
        else:
            seq = parse_sequence(raw)
            name = custom_name or "a"
            start_idx = 0 if start_override in (None, "") else int(start_override)
            mode = "custom"

        if domain != "all":
            seq, indices = filter_sequence_by_domain(seq, start_idx, domain)
            if len(seq) < 4:
                raise ValueError(f"Domain '{domain}' left only {len(seq)} term(s). Increase terms to at least 20.")
            report_name = f"{name} [{domain}]"
            report_start = indices[0]
        else:
            indices = [start_idx + i for i in range(len(seq))]
            report_name = name
            report_start = start_idx

        engine = ConjectureEngine(train_ratio=train_ratio)
        report = engine.analyze(
            seq,
            name=report_name,
            start_idx=report_start,
            include_refuted=include_refuted,
            indices=indices,
        )
        data = report.to_dict()
        data["mode"] = mode
        data["domain"] = domain
        data["values"] = seq
        data["indices"] = indices
        _json_response(self, data)

    def _handle_compare(self, payload: Dict[str, Any]) -> None:
        seq_a_name = str(payload.get("seq_a", "")).strip().lower()
        seq_b_name = str(payload.get("seq_b", "")).strip().lower()
        if not seq_a_name or not seq_b_name:
            raise ValueError("Select both sequences to compare.")

        length = max(5, min(60, int(payload.get("length", 22))))
        train_ratio = float(payload.get("train_ratio", 0.6))
        include_refuted = bool(payload.get("include_refuted", True))

        seq_a, start_a = get_sequence(seq_a_name, length)
        seq_b, start_b = get_sequence(seq_b_name, length)
        common_start = max(start_a, start_b)
        if start_a < common_start:
            seq_a, _ = get_sequence(seq_a_name, length + (common_start - start_a))
        if start_b < common_start:
            seq_b, _ = get_sequence(seq_b_name, length + (common_start - start_b))

        engine = ConjectureEngine(train_ratio=train_ratio)
        report = engine.compare(
            seq_a,
            seq_a_name,
            seq_b,
            seq_b_name,
            start_idx=start_a,
            start_idx_b=start_b,
            include_refuted=include_refuted,
        )
        off_a = common_start - start_a
        off_b = common_start - start_b
        aligned_len = report.total_terms
        aligned_a = seq_a[off_a : off_a + aligned_len]
        aligned_b = seq_b[off_b : off_b + aligned_len]
        data = report.to_dict()
        data["seq_a"] = {"name": seq_a_name, "values": aligned_a}
        data["seq_b"] = {"name": seq_b_name, "values": aligned_b}
        data["indices"] = [common_start + i for i in range(aligned_len)]
        _json_response(self, data)


def run_server(host: str = "127.0.0.1", port: int = 8000, open_browser: bool = True) -> None:
    server = ThreadingHTTPServer((host, port), ConjectureHandler)
    print(f"ConjectureLab Web UI running on port {port}")
    print("Press Ctrl+C to stop.")
    if open_browser:
        webbrowser.open(f"http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down ConjectureLab server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
