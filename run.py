import json
import subprocess
import sys

subprocess.run([sys.executable, "-m", "pip", "install", "--only-binary=:all:", "pendulum", "aiohttp", "websockets", "pydantic", "attrs", "cattrs"])
subprocess.run([sys.executable, "-m", "pip", "install", "--no-deps", "highrise-bot-sdk==24.1.0"])

with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)

subprocess.run([
    sys.executable, "-m", "highrise",
    "main:Bot",
    cfg["room_id"],
    cfg["api_token"]
])
