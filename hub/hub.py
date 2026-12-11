"""MY AI HUB - a localhost-only launcher page.

Listens on 127.0.0.1 only. It can run nothing except the fixed actions below.
Every launch request needs a per-run token, and requests with a foreign Host
header are refused, so other websites cannot trigger it.
"""
import json
import os
import secrets
import subprocess
import sys
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST, PORT = "127.0.0.1", 8765
URL = f"http://{HOST}:{PORT}/"
HERE = Path(__file__).resolve().parent
LOCAL = Path(os.environ["LOCALAPPDATA"])

CURSOR = LOCAL / "Programs" / "cursor" / "Cursor.exe"
OPEN_WEBUI = LOCAL / "Programs" / "open-webui" / "open-webui.exe"
OLLAMA_APP = LOCAL / "Programs" / "Ollama" / "ollama app.exe"
CLINE_WORKSPACE = Path(r"C:\AI-Tools\Cline-Test")
OMNIROUTE_URL = "http://127.0.0.1:20128"
OLLAMA_URL = "http://127.0.0.1:11434"

TOKEN = secrets.token_urlsafe(24)


def run(*command):
    env = {k: v for k, v in os.environ.items() if k != "ELECTRON_RUN_AS_NODE"}
    subprocess.Popen([str(c) for c in command], env=env, close_fds=True)


ACTIONS = {
    "chat": lambda: run(OPEN_WEBUI),
    "cursor": lambda: run(CURSOR),
    "cline": lambda: run(CURSOR, CLINE_WORKSPACE),
    "omniroute": lambda: webbrowser.open(OMNIROUTE_URL),
    "ollama": lambda: run(OLLAMA_APP),
}


def fetch(url):
    # ignore any system proxy: these are loopback addresses
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(url, timeout=3) as response:
        return response.read()


def status():
    result = {"ollama": False, "omniroute": False, "models": []}
    try:
        tags = json.loads(fetch(OLLAMA_URL + "/api/tags"))
        result["ollama"] = True
        result["models"] = sorted(m["name"] for m in tags.get("models", []))
    except (OSError, ValueError, KeyError):
        pass
    try:
        fetch(OMNIROUTE_URL + "/api/health")
        result["omniroute"] = True
    except urllib.error.HTTPError:
        result["omniroute"] = True  # it answered
    except OSError:
        pass
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, code, body, kind="application/json"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def local_host(self):
        return self.headers.get("Host") in (f"{HOST}:{PORT}", f"localhost:{PORT}")

    def do_GET(self):
        if not self.local_host():
            return self.reply(403, "{}")
        if self.path == "/":
            page = (HERE / "index.html").read_text(encoding="utf-8")
            return self.reply(200, page.replace("__TOKEN__", TOKEN), "text/html")
        if self.path == "/status":
            return self.reply(200, json.dumps(status()))
        return self.reply(404, "{}")

    def do_POST(self):
        sent = self.headers.get("X-Hub-Token", "")
        if not self.local_host() or not secrets.compare_digest(sent.encode(), TOKEN.encode()):
            return self.reply(403, '{"error": "Reload the page and try again."}')
        action = ACTIONS.get(self.path.removeprefix("/launch/"))
        if action is None:
            return self.reply(404, '{"error": "Unknown action."}')
        try:
            action()
        except OSError as error:
            return self.reply(500, json.dumps({"error": f"Could not launch: {error.strerror}"}))
        return self.reply(200, '{"ok": true}')


class Server(ThreadingHTTPServer):
    allow_reuse_address = False  # on Windows, True would let two hubs share the port


if __name__ == "__main__":
    try:
        server = Server((HOST, PORT), Handler)
    except OSError:
        server = None  # already running: just open the page
    if "--no-browser" not in sys.argv:
        webbrowser.open(URL)
    if server:
        server.serve_forever()
