from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .analyst_feedback import build_review_context, record_feedback, summarize_feedback
from .store import LiveEventStore, utc_now


class LiveReadOnlyHandler(BaseHTTPRequestHandler):
    store_path: Path
    feedback_dir: Path | None = None
    allowed_origin = "http://localhost:8080"

    def _send_json(self, payload: object, status: int = 200) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", self.allowed_origin)
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler contract
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        try:
            limit = min(200, max(1, int(query.get("limit", [50])[0])))
        except ValueError:
            self._send_json({"error": "invalid_limit"}, status=400)
            return
        store = LiveEventStore(self.store_path)
        if parsed.path == "/health":
            self._send_json({"status": "ok", "service": "cyber-tgnn-live-read-only", "generated_at": utc_now()})
        elif parsed.path == "/summary":
            self._send_json(store.summary())
        elif parsed.path == "/events":
            self._send_json(store.recent_events(limit))
        elif parsed.path == "/links":
            self._send_json(store.recent_links(limit))
        elif parsed.path == "/review":
            event_id = query.get("event_id", [""])[0]
            try:
                self._send_json(build_review_context(store, event_id, self.feedback_dir or None))
            except KeyError:
                self._send_json({"error": "event_not_found", "raw_entity_values_exposed": False}, status=404)
        elif parsed.path == "/feedback/summary":
            self._send_json(summarize_feedback(self.feedback_dir or None))
        else:
            self._send_json({"error": "not_found", "read_only": True}, status=404)

    def do_POST(self) -> None:  # noqa: N802 - stdlib handler contract
        parsed = urlparse(self.path)
        if parsed.path == "/feedback":
            try:
                length = int(self.headers.get("Content-Length", "0") or 0)
            except ValueError:
                self._send_json({"error": "invalid_content_length", "feedback_saved": False}, status=400)
                return
            if length < 0:
                self._send_json({"error": "invalid_content_length", "feedback_saved": False}, status=400)
                return
            if length > 8192:
                self._send_json({"error": "payload_too_large", "feedback_saved": False}, status=413)
                return
            try:
                body = self.rfile.read(length).decode("utf-8") if length else "{}"
                payload = json.loads(body)
                if not isinstance(payload, dict):
                    self._send_json({"error": "payload_must_be_object", "feedback_saved": False}, status=400)
                    return
                result = record_feedback(LiveEventStore(self.store_path), payload, self.feedback_dir or None)
                self._send_json(result, status=201)
            except KeyError:
                self._send_json({"error": "event_not_found", "feedback_saved": False}, status=404)
            except (json.JSONDecodeError, ValueError) as exc:
                self._send_json({"error": str(exc), "feedback_saved": False}, status=400)
            return
        self._send_json({"error": "method_not_allowed", "read_only": True}, status=405)

    def do_OPTIONS(self) -> None:  # noqa: N802 - stdlib handler contract
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", self.allowed_origin)
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        return


def create_server(
    store_path: str | Path,
    host: str = "127.0.0.1",
    port: int = 8765,
    feedback_dir: str | Path | None = None,
) -> ThreadingHTTPServer:
    handler = type(
        "ConfiguredLiveHandler",
        (LiveReadOnlyHandler,),
        {"store_path": Path(store_path), "feedback_dir": Path(feedback_dir) if feedback_dir else None},
    )
    return ThreadingHTTPServer((host, int(port)), handler)
