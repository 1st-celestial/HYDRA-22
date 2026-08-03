"""
Hydra-22 — Web Server Module
Serves a health endpoint so uptime monitors (UptimeRobot) can ping it
and keep the Replit instance awake 24/7.
"""

from flask import Flask, jsonify
import threading

app = Flask(__name__)

START_TIME = None


@app.route("/")
def home():
    return "🐺 Hydra-22 is online!"


@app.route("/health")
def health():
    return jsonify({"status": "ok", "bot": "Hydra-22", "uptime_seconds": _uptime()})


def _uptime() -> int:
    """Return seconds since the server started."""
    global START_TIME
    if START_TIME is None:
        return 0
    import time
    return int(time.time() - START_TIME)


def run_web_server(port: int = 8080):
    """Start the Flask web server (blocking)."""
    global START_TIME
    import time
    START_TIME = time.time()
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)


def start_web_server_thread(port: int = 8080):
    """Start the web server in a background thread."""
    t = threading.Thread(target=run_web_server, args=(port,), daemon=True)
    t.start()
    return t