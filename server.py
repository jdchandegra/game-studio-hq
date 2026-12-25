"""Lightweight local dev server for the Game Studio HQ Dashboard UI."""

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATE_FILE = ROOT / "data" / "studio_state.json"


class StudioHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self):
        if self.path == "/api/state":
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            STATE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":true}')
            return
        self.send_response(404)
        self.end_headers()


if __name__ == "__main__":
    port = 8787
    print(f"Game Studio HQ UI running at http://localhost:{port}/dashboard/")
    ThreadingHTTPServer(("127.0.0.1", port), StudioHandler).serve_forever()
