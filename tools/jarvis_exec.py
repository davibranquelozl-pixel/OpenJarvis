#!/usr/bin/env python3
"""Local-first Jarvis executive project tracker. Python 3.11+, standard library only."""
from __future__ import annotations

import argparse
import json
import os
import tempfile
from datetime import date, datetime
from pathlib import Path
from typing import Any

DEFAULT_FILE = Path(os.environ.get("JARVIS_EXEC_DATA", "~/.jarvis/executive.json")).expanduser()
STATUSES = {"idea", "planned", "active", "blocked", "shipped", "paused"}


def blank_store() -> dict[str, Any]:
    return {"schema_version": 1, "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"), "projects": [], "tasks": [], "decisions": []}


def load_store(path: Path = DEFAULT_FILE) -> dict[str, Any]:
    if not path.exists():
        return blank_store()
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or not all(isinstance(data.get(k), list) for k in ("projects", "tasks", "decisions")):
        raise ValueError("Unsupported or invalid tracker data schema")
    return data


def save_store(data: dict[str, Any], path: Path = DEFAULT_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    fd, tmp = tempfile.mkstemp(prefix=".jarvis-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def add_project(data: dict[str, Any], name: str, purpose: str = "", status: str = "planned") -> dict[str, Any]:
    if status not in STATUSES:
        raise ValueError(f"Invalid status: {status}")
    if any(p["name"].casefold() == name.casefold() for p in data["projects"]):
        raise ValueError("Project name already exists")
    project = {"id": name.strip().lower().replace(" ", "-"), "name": name.strip(), "purpose": purpose,
               "status": status, "success_metric": "", "next_action": "", "blockers": [],
               "risk": "", "backlog": [], "created_at": date.today().isoformat()}
    if not project["name"]:
        raise ValueError("Project name cannot be empty")
    data["projects"].append(project)
    return project


def add_task(data: dict[str, Any], title: str, project_id: str = "", due: str = "") -> dict[str, Any]:
    if not title.strip():
        raise ValueError("Task title cannot be empty")
    if project_id and not any(p["id"] == project_id for p in data["projects"]):
        raise ValueError(f"Unknown project id: {project_id}")
    if due:
        date.fromisoformat(due)
    task = {"id": f"task-{len(data['tasks']) + 1}", "title": title.strip(), "project_id": project_id,
            "status": "open", "due": due, "created_at": date.today().isoformat(), "completed_at": ""}
    data["tasks"].append(task)
    return task


def complete_task(data: dict[str, Any], task_id: str) -> dict[str, Any]:
    task = next((t for t in data["tasks"] if t["id"] == task_id), None)
    if task is None:
        raise ValueError(f"Task not found: {task_id}")
    task["status"] = "done"
    task["completed_at"] = date.today().isoformat()
    return task


def dashboard(data: dict[str, Any]) -> str:
    today = date.today().isoformat()
    lines = [f"JARVIS EXECUTIVE DASHBOARD — {today}", "", "PROJECTS"]
    for p in data["projects"]:
        lines.append(f"- [{p['status']}] {p['name']} | next: {p.get('next_action') or 'define next action'}")
        if p.get("blockers"):
            lines.append(f"  blockers: {', '.join(p['blockers'])}")
    lines += ["", "OPEN TASKS"]
    open_tasks = [t for t in data["tasks"] if t["status"] == "open"]
    if not open_tasks:
        lines.append("- No open tasks")
    for t in open_tasks:
        due = f" (due {t['due']})" if t.get("due") else ""
        lines.append(f"- {t['id']}: {t['title']}{due}")
    overdue = [t for t in open_tasks if t.get("due") and t["due"] < today]
    lines += ["", f"Overdue: {len(overdue)} | Open: {len(open_tasks)} | Projects: {len(data['projects'])}"]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=DEFAULT_FILE, help="Tracker JSON path (default: ~/.jarvis/executive.json)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("dashboard")
    lp = sub.add_parser("projects")
    ap = sub.add_parser("add-project"); ap.add_argument("name"); ap.add_argument("--purpose", default=""); ap.add_argument("--status", choices=sorted(STATUSES), default="planned")
    at = sub.add_parser("add-task"); at.add_argument("title"); at.add_argument("--project", default=""); at.add_argument("--due", default="")
    ct = sub.add_parser("complete"); ct.add_argument("task_id")
    sub.add_parser("tasks")
    ex = sub.add_parser("export"); ex.add_argument("destination", type=Path)
    im = sub.add_parser("import"); im.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        data = load_store(args.file)
        if args.cmd == "dashboard":
            print(dashboard(data))
        elif args.cmd == "projects":
            for p in data["projects"]: print(f"{p['id']} | {p['status']} | {p['name']} | next: {p.get('next_action') or '-'}")
        elif args.cmd == "add-project":
            print(json.dumps(add_project(data, args.name, args.purpose, args.status), ensure_ascii=False, indent=2)); save_store(data, args.file)
        elif args.cmd == "add-task":
            print(json.dumps(add_task(data, args.title, args.project, args.due), ensure_ascii=False, indent=2)); save_store(data, args.file)
        elif args.cmd == "complete":
            print(json.dumps(complete_task(data, args.task_id), ensure_ascii=False, indent=2)); save_store(data, args.file)
        elif args.cmd == "tasks":
            for t in data["tasks"]: print(f"{t['id']} | {t['status']} | {t['title']} | due: {t.get('due') or '-'}")
        elif args.cmd == "export":
            args.destination.parent.mkdir(parents=True, exist_ok=True); args.destination.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"); print(f"Exported to {args.destination}")
        elif args.cmd == "import":
            incoming = json.loads(args.source.read_text(encoding="utf-8"))
            if incoming.get("schema_version") != 1 or not all(isinstance(incoming.get(k), list) for k in ("projects", "tasks", "decisions")): raise ValueError("Invalid import schema")
            save_store(incoming, args.file); print(f"Restored {len(incoming['projects'])} projects and {len(incoming['tasks'])} tasks")
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.exit(2, f"jarvis-exec: error: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
