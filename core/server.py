"""Loopback-only staging HTTP service; use SSH forwarding remotely."""
import argparse
import base64
import hmac
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from . import __version__
from .telemetry import snapshot

WEB = Path(__file__).resolve().parent.parent / "web"
ASSETS = {"/": ("index.html", "text/html; charset=utf-8"),
          "/app.css": ("app.css", "text/css; charset=utf-8"),
          "/app.js": ("app.js", "application/javascript; charset=utf-8"),
          "/icon.svg": ("icon.svg", "image/svg+xml")}

class Server(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, address, password, collector=snapshot):
        if address[0] != "127.0.0.1":
            raise ValueError("CORE staging is loopback only")
        if len(password) < 24 or not password.isascii() or not password.isalnum():
            raise ValueError("CORE_PASSWORD must be at least 24 ASCII alphanumeric characters")
        self.expected = b"Basic " + base64.b64encode(("core:"+password).encode("ascii"))
        self.collector = collector
        self.sample_lock = threading.Lock()
        self.cached = None
        self.sample_time = 0
        super().__init__(address, Handler)
    def sample(self):
        with self.sample_lock:
            if self.cached is None or time.monotonic()-self.sample_time >= 3:
                self.cached = self.collector()
                self.sample_time = time.monotonic()
            return self.cached

class Handler(BaseHTTPRequestHandler):
    server_version = "CORE"
    sys_version = ""
    def setup(self):
        super().setup()
        self.connection.settimeout(5)
    def log_message(self, fmt, *args):
        pass
    def send(self, status, payload, kind="application/json; charset=utf-8", challenge=False):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        if challenge:
            self.send_header("WWW-Authenticate", 'Basic realm="CORE staging"')
        self.end_headers()
        self.wfile.write(payload)
    def json(self, status, data, challenge=False):
        self.send(status, json.dumps(data, allow_nan=False).encode(), challenge=challenge)
    def do_GET(self):
        host = self.headers.get("Host", "")
        hostname, sep, number = host.partition(":")
        if hostname not in {"localhost", "127.0.0.1"} or (sep and not number.isdigit()):
            return self.json(400, {"error":"Invalid host"})
        path = urlsplit(self.path).path
        if path == "/api/v1/health":
            return self.json(200, {"service":"core","version":__version__,"status":"ok"})
        supplied = self.headers.get("Authorization", "").encode("utf-8")
        if not hmac.compare_digest(supplied, self.server.expected):
            return self.json(401, {"error":"Authentication required"}, challenge=True)
        if path == "/api/v1/host":
            try:
                return self.json(200, self.server.sample())
            except (OSError, ValueError, RuntimeError):
                return self.json(503, {"error":"Telemetry unavailable"})
        if path in ASSETS:
            name, kind = ASSETS[path]
            try:
                return self.send(200, (WEB/name).read_bytes(), kind)
            except OSError:
                return self.json(503, {"error":"Asset unavailable"})
        return self.json(404, {"error":"Not found"})
    def do_POST(self):
        self.json(405, {"error":"Read-only release"})
    do_PUT = do_PATCH = do_DELETE = do_POST

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=8787)
    args = p.parse_args()
    password = os.environ.get("CORE_PASSWORD", "")
    try:
        server = Server(("127.0.0.1", args.port), password)
    except (ValueError, OSError) as e:
        p.error(str(e))
    print("CORE listening on loopback port", server.server_port, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
