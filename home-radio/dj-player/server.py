#!/usr/bin/env python3
"""Yappyverse Radio DJ player + agent bridge. Standard library only.

Run:   python3 server.py            (serves on http://0.0.0.0:8080)
Agent: curl -X POST localhost:8080/api/command -d '{"text":"next"}'
       curl localhost:8080/api/state
Set RADIO_TOKEN to require header X-Radio-Token on /api/command.
"""
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = os.environ.get("RADIO_TOKEN", "")
PORT = int(os.environ.get("RADIO_PORT", "8080"))
lock = threading.Lock()
queue: list[str] = []
state: dict = {}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=HERE, **kw)

    def _json(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(min(n, 65536)) if n else b"{}"
        try:
            return json.loads(raw or b"{}")
        except ValueError:
            return {}

    def do_GET(self):
        if self.path.startswith("/api/next"):
            with lock:
                cmds = queue[:]
                queue.clear()
            return self._json(200, {"commands": cmds})
        if self.path.startswith("/api/state"):
            with lock:
                return self._json(200, state)
        return super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/command"):
            if TOKEN and self.headers.get("X-Radio-Token") != TOKEN:
                return self._json(401, {"error": "bad token"})
            text = str(self._body().get("text", "")).strip()[:500]
            if not text:
                return self._json(400, {"error": "send {\"text\": \"next\"}"})
            with lock:
                queue.append(text)
            return self._json(202, {"queued": text})
        if self.path.startswith("/api/state"):
            body = self._body()
            with lock:
                state.clear()
                state.update({k: body.get(k) for k in ("now", "next", "playing", "shuffle", "volume")})
            return self._json(204, {})
        return self._json(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        if "/api/next" not in (args[0] if args else ""):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    print(f"Yappyverse Radio on http://localhost:{PORT}  (agent: POST /api/command)")
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
