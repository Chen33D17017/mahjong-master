"""Run the local manual board UI with ``uv run python ui/app.py``."""

from __future__ import annotations

import json
import sys
import tempfile
from threading import Lock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mahjong.ui_adapter import analyze_gang_payload, analyze_payload, evaluate_payload, probability_payload, recommend_payload
from mahjong.vision.mad4mahjong import Mad4MahjongDetector
from mahjong.vision.upload import extract_image_upload


UI_ROOT = Path(__file__).resolve().parent
_vision_detector: Mad4MahjongDetector | None = None
_vision_lock = Lock()


def get_vision_detector() -> Mad4MahjongDetector:
    global _vision_detector
    with _vision_lock:
        if _vision_detector is None:
            _vision_detector = Mad4MahjongDetector()
        return _vision_detector


class UIRequestHandler(BaseHTTPRequestHandler):
    def send_json(self, response: dict[str, object], status: int = 200) -> None:
        content = json.dumps(response, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:  # noqa: N802
        if urlparse(self.path).path == "/static/board_editor.js":
            content = (UI_ROOT / "static" / "board_editor.js").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/javascript; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return
        pages = {
            "/": "index.html",
            "/index.html": "index.html",
            "/m2b": "m2b.html",
            "/m2c": "m2c.html",
            "/m3a": "m3a.html",
            "/m1-samples": "m1_samples.html",
        }
        page = pages.get(urlparse(self.path).path)
        if page is None:
            self.send_error(404)
            return
        content = (UI_ROOT / "static" / page).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:  # noqa: N802
        route = urlparse(self.path).path
        if route not in {"/api/evaluate", "/api/analyze", "/api/gang-analyze", "/api/recommend", "/api/probability", "/api/vision"}:
            self.send_error(404)
            return
        if route == "/api/vision":
            self.handle_vision_upload()
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length))
            if route == "/api/analyze":
                result = analyze_payload(payload)
            elif route == "/api/gang-analyze":
                result = analyze_gang_payload(payload)
            elif route == "/api/recommend":
                result = recommend_payload(payload)
            elif route == "/api/probability":
                result = probability_payload(payload)
            else:
                result = evaluate_payload(payload)
            response = {"ok": True, "result": result}
            status = 200
        except (ValueError, TypeError, json.JSONDecodeError) as error:
            response = {"ok": False, "error": str(error)}
            status = 400
        self.send_json(response, status)

    def handle_vision_upload(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            content_type = self.headers.get("Content-Type", "")
            image_bytes, suffix = extract_image_upload(
                content_type, self.rfile.read(length)
            )
            with tempfile.NamedTemporaryFile(suffix=suffix) as image_file:
                image_file.write(image_bytes)
                image_file.flush()
                result = get_vision_detector().detect(image_file.name)
            self.send_json({"ok": True, "result": result.to_dict()})
        except RuntimeError as error:
            self.send_json({"ok": False, "error": str(error)}, 503)
        except (OSError, ValueError, TypeError) as error:
            self.send_json({"ok": False, "error": str(error)}, 400)

    def log_message(self, format: str, *args: object) -> None:
        print(f"[ui] {format % args}")


def main() -> None:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = ThreadingHTTPServer(("127.0.0.1", port), UIRequestHandler)
    print(f"Mahjong board UI: http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping UI")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
