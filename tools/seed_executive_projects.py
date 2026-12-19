#!/usr/bin/env python3
"""Idempotently seed executive projects from data/jarvis-projects.json into Jarvis API."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = os.environ.get("JARVIS_API_URL", "http://127.0.0.1:8000").rstrip("/")
API_KEY = os.environ.get("OPENJARVIS_API_KEY", "")
SOURCE = Path(__file__).resolve().parents[1] / "data" / "jarvis-projects.json"


def request_json(path: str, method: str = "GET", payload: dict | None = None):
    headers = {"Accept": "application/json"}
    body = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    req = Request(BASE + path, data=body, headers=headers, method=method)
    with urlopen(req, timeout=15) as response:
        raw = response.read()
        return json.loads(raw) if raw else {}


def main() -> int:
    try:
        source = json.loads(SOURCE.read_text(encoding="utf-8"))
        existing = request_json("/v1/executive/projects").get("projects", [])
        names = {str(p.get("name", "")).casefold() for p in existing}
        created = skipped = 0
        for p in source.get("projects", []):
            name = str(p.get("name", "")).strip()
            if not name:
                continue
            if name.casefold() in names:
                print(f"SKIP already exists: {name}")
                skipped += 1
                continue
            payload = {
                "name": name,
                "purpose": p.get("purpose", ""),
                "status": p.get("status", "planned"),
                "success_metric": p.get("success_metric", ""),
                "next_action": p.get("next_action", ""),
                "risk": p.get("risk", ""),
                "blockers": p.get("blockers", []),
                "backlog": p.get("backlog", []),
            }
            result = request_json("/v1/executive/projects", "POST", payload)
            print(f"CREATED: {result.get('project', {}).get('name', name)}")
            names.add(name.casefold())
            created += 1
        print(f"Done. Created {created}; skipped existing {skipped}.")
        return 0
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code}: {detail}", file=sys.stderr)
        return 2
    except (OSError, URLError, json.JSONDecodeError, KeyError) as exc:
        print(f"Seed failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
