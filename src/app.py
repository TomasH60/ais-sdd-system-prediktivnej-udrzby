"""Vstupný bod lokálneho webového pilota."""

import argparse
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
from time import monotonic
from urllib.parse import parse_qs, urlsplit

from .bs01 import MeasurementHandler, RequestError
from .pilot import Pilot


ROOT = Path(__file__).resolve().parents[1]
ASSETS = {
    "/": ("index.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
}


class PilotHandler(MeasurementHandler):
    def do_GET(self):
        target = urlsplit(self.path)
        try:
            if target.path == "/api/state":
                self.send_json(200, self.server.service.view(parse_qs(target.query)))
                return
            if target.path not in ASSETS:
                raise RequestError(404, "unknown_endpoint")
            file, media = ASSETS[target.path]
            payload = (ROOT / "src" / "web" / file).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", f"{media}; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except RequestError as error:
            self.send_json(error.status, {"error": error.code})

    def do_POST(self):
        if self.path == "/measurements":
            return super().do_POST()
        try:
            if not self.path.startswith("/api/actions/"):
                raise RequestError(404, "unknown_endpoint")
            action = self.path.removeprefix("/api/actions/")
            result = self.server.service.action(action, self.headers.get("X-Demo-Role", ""), self.read_json())
            self.send_json(200, result)
        except RequestError as error:
            self.send_json(error.status, {"error": error.code})


class PilotServer(ThreadingHTTPServer):
    def __init__(self, service, port):
        self.service = service
        self.next_check = 0
        super().__init__(("127.0.0.1", port), PilotHandler)

    def service_actions(self):
        if monotonic() >= self.next_check:
            self.service.check_monitoring()
            self.next_check = monotonic() + 15


def main():
    parser = argparse.ArgumentParser(description="Lokálny webový pilot prediktívnej údržby.")
    parser.add_argument("--db", type=Path, default=Path("pilot-v2.sqlite3"))
    parser.add_argument("--config", type=Path, default=ROOT / "generated" / "demo-devices.json")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--empty", action="store_true", help="Spusti bez syntetických ukážkových meraní.")
    args = parser.parse_args()
    limits = json.loads(args.config.read_text(encoding="utf-8"))
    with PilotServer(Pilot(args.db, limits, seed=not args.empty), args.port) as server:
        print(f"Webový pilot beží na http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
