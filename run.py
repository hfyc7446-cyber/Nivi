import json
import subprocess

with open("config.json", "r", encoding="utf-8") as f:
    cfg = json.load(f)

subprocess.run([
    "highrise",
    "main:Bot",
    cfg["room_id"],
    cfg["api_token"]
])
