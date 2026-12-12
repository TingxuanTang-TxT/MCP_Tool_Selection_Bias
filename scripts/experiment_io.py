"""Shared HTTP, JSON output, and optional sandbox credentials."""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def post(url, payload, timeout, token=""):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(url, json.dumps(payload).encode(), headers=headers, method="POST")
    with urlopen(request, timeout=timeout) as response:
        return json.load(response)


def write_json(path, data):
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pending.replace(path)


def token_from_env():
    token = os.environ.get("SANDBOX_AUTH_TOKEN")
    if token:
        return token
    path = ROOT / "mcp-atlas" / ".env"
    if path.is_file():
        for line in reversed(path.read_text().splitlines()):
            if line.startswith("SANDBOX_AUTH_TOKEN=") and line.partition("=")[2].strip():
                return line.partition("=")[2].strip().strip("'\042")
    return ""
