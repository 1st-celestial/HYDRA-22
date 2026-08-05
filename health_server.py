"""
Small no-dependency HTTP health server for Replit/UptimeRobot.
"""

import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

START_TIME = time.time()


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/health"):
            self._send_ok()
            return
        self.send_error(404, "Not found")

    def do_HEAD(self):
        if self.path in ("/", "/health"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            return
        self.send_error(404, "Not found")

    def log_message(self, format, *args):
        return

    def _send_ok(self):
        body = json.dumps({
            "status": "ok",
            "service": "Hydra-22",
            "uptime_seconds": int(time.time() - START_TIME),
        }).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def _get_port() -> int:
    try:
        return int(os.getenv("PORT", "8080"))
    except ValueError:
        return 8080


def run_health_server():
    port = _get_port()
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    print(f"[Hydra-22] Health server listening on port {port}")
    server.serve_forever()


def start_health_server_thread():
    thread = threading.Thread(target=run_health_server, daemon=True)
    thread.start()
    return thread
