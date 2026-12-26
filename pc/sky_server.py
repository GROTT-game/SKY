from __future__ import annotations

import argparse
import json
import logging
import mimetypes
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
UI_DIR = ROOT / "shared" / "ui"
DATA_DIR = Path(__file__).resolve().parent / "data"
SETTINGS_FILE = DATA_DIR / "settings.json"
HOST = "127.0.0.1"
PORT = 8765

DEFAULT_SETTINGS = {
    "assistant_name": "SKY",
    "theme": "midnight",
    "launch_on_startup": False,
    "camera_enabled": False,
    "microphone_enabled": False,
    "room_awareness_enabled": False,
}


def load_settings() -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not SETTINGS_FILE.exists():
        save_settings(DEFAULT_SETTINGS)
    try:
        stored = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        return {**DEFAULT_SETTINGS, **stored}
    except (OSError, json.JSONDecodeError):
        logging.exception("Could not read settings; using safe defaults.")
        return DEFAULT_SETTINGS.copy()


def save_settings(settings: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    temporary = SETTINGS_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    temporary.replace(SETTINGS_FILE)


class SkyHandler(SimpleHTTPRequestHandler):
    server_version = "SKY/0.1"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(UI_DIR), **kwargs)

    def log_message(self, fmt, *args):
        logging.info("%s - %s", self.address_string(), fmt % args)

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            self._json(200, {"ok": True, "service": "SKY", "version": "0.1.0"})
            return
        if path == "/api/status":
            self._json(200, {
                "assistant": "SKY",
                "state": "online",
                "host": "Windows PC",
                "ai": "not configured",
                "phone": "not paired",
                "camera": "off",
                "microphone": "off",
            })
            return
        if path == "/api/settings":
            self._json(200, load_settings())
            return
        if path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/settings":
            self._json(404, {"error": "Endpoint not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 16_384:
                self._json(400, {"error": "Invalid request size"})
                return
            incoming = json.loads(self.rfile.read(length))
            if not isinstance(incoming, dict):
                raise ValueError("Settings must be an object")

            current = load_settings()
            allowed = {"assistant_name", "theme", "launch_on_startup"}
            for key, value in incoming.items():
                if key not in allowed:
                    self._json(400, {"error": f"Setting not allowed: {key}"})
                    return
                if key == "assistant_name":
                    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 24:
                        raise ValueError("Assistant name must be 1–24 characters")
                    current[key] = value.strip()
                elif key == "theme":
                    if value not in {"midnight", "light"}:
                        raise ValueError("Unknown theme")
                    current[key] = value
                elif key == "launch_on_startup":
                    if not isinstance(value, bool):
                        raise ValueError("launch_on_startup must be true or false")
                    current[key] = value

            save_settings(current)
            self._json(200, {"ok": True, "settings": current})
        except (ValueError, json.JSONDecodeError) as exc:
            self._json(400, {"error": str(exc)})


def main():
    parser = argparse.ArgumentParser(description="Run the SKY local dashboard.")
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args()

    if not 1 <= args.port <= 65535:
        raise SystemExit("Port must be between 1 and 65535.")

    logging.basicConfig(level=logging.INFO, format="[SKY] %(message)s")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((HOST, args.port), SkyHandler)
    print(f"SKY is ready: http://{HOST}:{args.port}")
    print("Local-only mode is enabled. Phone pairing is not available yet.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping SKY...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
