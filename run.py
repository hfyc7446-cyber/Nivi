import json
import os
import subprocess
import sys
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

class KeepAliveHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Navy_Gazelle Bot is Running 24/7!")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

def start_web_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), KeepAliveHandler)
    server.serve_forever()

threading.Thread(target=start_web_server, daemon=True).start()

subprocess.run([sys.executable, "-m", "pip", "install", "--only-binary=:all:", "pendulum", "aiohttp", "websockets", "pydantic", "attrs", "cattrs"])
subprocess.run([sys.executable, "-m", "pip", "install", "setuptools==69.5.1", "quattro", "click"])
subprocess.run([sys.executable, "-m", "pip", "install", "--no-deps", "highrise-bot-sdk==24.1.0"])

with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)

subprocess.run([
    sys.executable, "-m", "highrise",
    "main:Bot",
    cfg["room_id"],
    cfg["api_token"]
])
