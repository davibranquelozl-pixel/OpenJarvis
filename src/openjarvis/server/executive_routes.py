"""Persistent executive project/task API for the personal Jarvis layer.

State is stored in OpenJarvis' configured data directory by default. The
app.state.executive_db_path attribute can override it for tests/embedders.
"""
from __future__ import annotations

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Iterator, Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

router = APIRouter(prefix="/v1/executive", tags=["executive"])

ProjectStatus = Literal["idea", "planned", "active", "blocked", "shipped", "paused"]
TaskStatus = Literal["open", "in_progress", "done", "cancelled"]
DecisionStatus = Literal["proposed", "accepted", "rejected", "revisit"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _database_path(request: Request) -> Path:
    configured = getattr(request.app.state, "executive_db_path", None)
    if configured:
        return Path(configured).expanduser()
    from openjarvis.core.paths import get_data_dir
    return get_data_dir() / "executive.sqlite3"


@contextmanager
def _connection(request: Request) -> Iterator[sqlite3.Connection]:
    path = _database_path(request)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 10000")
    try:
        _initialize(conn)
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _initialize(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS executive_projects (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL UNIQUE COLLATE NOCASE,
            purpose TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL CHECK(status IN ('idea','planned','active','blocked','shipped','paused')),
            success_metric TEXT NOT NULL DEFAULT '',
            next_action TEXT NOT NULL DEFAULT '',
            risk TEXT NOT NULL DEFAULT '',
            blockers_json TEXT NOT NULL DEFAULT '[]',
            backlog_json TEXT NOT NULL DEFAULT '[]',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS executive_tasks (
            id TEXT PRIMARY KEY,
            project_id TEXT REFERENCES executive_projects(id) ON DELETE RESTRICT,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL CHECK(status IN ('open','in_progress','done','cancelled')),
            due_date TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            completed_at TEXT NOT NULL DEFAULT ''
        );
        CREATE INDEX IF NOT EXISTS idx_executive_tasks_status_due
            ON executive_tasks(status, due_date);
        CREATE INDEX IF NOT EXISTS idx_executive_tasks_project
            ON executive_tasks(project_id);
        CREATE TABLE IF NOT EXISTS executive_decisions (
            id TEXT PRIMARY KEY,
            project_id TEXT REFERENCES executive_projects(id) ON DELETE SET NULL,
            title TEXT NOT NULL,
            rationale TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL CHECK(status IN ('proposed','accepted','rejected','revisit')),
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        """
    )


def _json_list(value: str) -> list[str]:
    try:
        parsed = json.loads(value)
    except (TypeError, json.JSONDecodeError):
        return []
    return parsed if isinstance(parsed, list) else []


def _project(row: sqlite3.Row) -> dict[str, Any]:
    item = dict(row)
    item["blockers"] = _json_list(item.pop("blockers_json"))
    item["backlog"] = _json_list(item.pop("backlog_json"))
    return item


def _validate_date(value: str) -> str:
    if value:
        try:
            date.fromisoformat(value)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="due_date must use YYYY-MM-DD") from exc
    return value


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    purpose: str = Field(default="", max_length=2000)
    status: ProjectStatus = "planned"
    success_metric: str = Field(default="", max_length=500)
    next_action: str = Field(default="", max_length=500)
    risk: str = Field(default="", max_length=2000)
    blockers: list[str] = Field(default_factory=list)
    backlog: list[str] = Field(default_factory=list)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    purpose: str | None = Field(default=None, max_length=2000)
    status: ProjectStatus | None = None
    success_metric: str | None = Field(default=None, max_length=500)
    next_action: str | None = Field(default=None, max_length=500)
    risk: str | None = Field(default=None, max_length=2000)
    blockers: list[str] | None = None
    backlog: list[str] | None = None


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    project_id: str | None = None
    description: str = Field(default="", max_length=3000)
    due_date: str = ""


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=240)
    project_id: str | None = None
    description: str | None = Field(default=None, max_length=3000)
    due_date: str | None = None
    status: TaskStatus | None = None


class DecisionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    project_id: str | None = None
    rationale: str = Field(default="", max_length=3000)
    status: DecisionStatus = "proposed"


class DecisionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=240)
    project_id: str | None = None
    rationale: str | None = Field(default=None, max_length=3000)
    status: DecisionStatus | None = None


@router.get("/export")
def export_executive_data(request: Request):
    """Export a portable JSON snapshot of all executive records."""
    with _connection(request) as conn:
        projects = conn.execute(
            "SELECT * FROM executive_projects ORDER BY name COLLATE NOCASE"
        ).fetchall()
        tasks = conn.execute(
            "SELECT * FROM executive_tasks ORDER BY created_at, id"
        ).fetchall()
        decisions = conn.execute(
            "SELECT * FROM executive_decisions ORDER BY created_at, id"
        ).fetchall()
    return {
        "schema_version": 1,
        "exported_at": _now(),
        "projects": [_project(row) for row in projects],
        "tasks": [dict(row) for row in tasks],
        "decisions": [dict(row) for row in decisions],
    }


@router.get("/summary")
def executive_summary(request: Request):
    today = date.today().isoformat()
    with _connection(request) as conn:
        project_rows = conn.execute(
            "SELECT status, COUNT(*) AS count FROM executive_projects GROUP BY status"
        ).fetchall()
        task_rows = conn.execute(
            "SELECT status, COUNT(*) AS count FROM executive_tasks GROUP BY status"
        ).fetchall()
        open_count = conn.execute(
            "SELECT COUNT(*) FROM executive_tasks WHERE status IN ('open','in_progress')"
        ).fetchone()[0]
        overdue_count = conn.execute(
            "SELECT COUNT(*) FROM executive_tasks WHERE status IN ('open','in_progress') "
            "AND due_date <> '' AND due_date < ?", (today,)
        ).fetchone()[0]
        next_tasks = conn.execute(
            """
            SELECT t.*, p.name AS project_name
            FROM executive_tasks t LEFT JOIN executive_projects p ON p.id=t.project_id
            WHERE t.status IN ('open','in_progress')
            ORDER BY CASE WHEN t.due_date='' THEN 1 ELSE 0 END, t.due_date, t.created_at
            LIMIT 8
            """
        ).fetchall()
        decisions = conn.execute(
            "SELECT COUNT(*) FROM executive_decisions WHERE status='proposed'"
        ).fetchone()[0]
        total_projects = conn.execute("SELECT COUNT(*) FROM executive_projects").fetchone()[0]
    return {
        "date": today,
        "project_status": {row["status"]: row["count"] for row in project_rows},
        "task_status": {row["status"]: row["count"] for row in task_rows},
        "total_projects": total_projects,
        "open_tasks": open_count,
        "overdue_tasks": overdue_count,
        "pending_decisions": decisions,
        "next_tasks": [dict(row) for row in next_tasks],
    }



@router.get("/review")
def daily_review(request: Request):
    """Return a compact, deterministic daily review from persisted executive data."""
    today = date.today().isoformat()
    with _connection(request) as conn:
        overdue = conn.execute(
            """SELECT t.id,t.title,t.due_date,p.name AS project_name
               FROM executive_tasks t LEFT JOIN executive_projects p ON p.id=t.project_id
               WHERE t.status IN ('open','in_progress') AND t.due_date<>'' AND t.due_date<?
               ORDER BY t.due_date,t.created_at LIMIT 20""", (today,)
        ).fetchall()
        due_today = conn.execute(
            """SELECT t.id,t.title,t.due_date,p.name AS project_name
               FROM executive_tasks t LEFT JOIN executive_projects p ON p.id=t.project_id
               WHERE t.status IN ('open','in_progress') AND t.due_date=?
               ORDER BY t.created_at LIMIT 20""", (today,)
        ).fetchall()
        blocked = conn.execute(
            "SELECT id,name,next_action,risk,blockers_json FROM executive_projects WHERE status='blocked' ORDER BY updated_at DESC LIMIT 10"
        ).fetchall()
        active = conn.execute(
            "SELECT id,name,next_action,success_metric FROM executive_projects WHERE status='active' AND next_action<>'' ORDER BY updated_at DESC LIMIT 10"
        ).fetchall()
        proposed = conn.execute(
            "SELECT id,title,rationale FROM executive_decisions WHERE status='proposed' ORDER BY updated_at DESC LIMIT 10"
        ).fetchall()
        open_tasks = conn.execute(
            """SELECT t.id,t.title,t.due_date,p.name AS project_name
               FROM executive_tasks t LEFT JOIN executive_projects p ON p.id=t.project_id
               WHERE t.status IN ('open','in_progress')
               ORDER BY CASE WHEN t.due_date='' THEN 1 ELSE 0 END,t.due_date,t.created_at LIMIT 10"""
        ).fetchall()
    return {
        "date": today,
        "overdue": [dict(row) for row in overdue],
        "due_today": [dict(row) for row in due_today],
        "blocked_projects": [
            {**dict(row), "blockers": _json_list(row["blockers_json"])}
            for row in blocked
        ],
        "active_project_next_actions": [dict(row) for row in active],
        "pending_decisions": [dict(row) for row in proposed],
        "suggested_focus": [dict(row) for row in open_tasks[:3]],
        "principle": "Pick one high-impact next action; do not treat this review as an autonomous plan.",
    }


@router.get("/projects")
def list_projects(request: Request):
    with _connection(request) as conn:
        rows = conn.execute(
            "SELECT * FROM executive_projects ORDER BY updated_at DESC, name COLLATE NOCASE"
        ).fetchall()
    return {"projects": [_project(row) for row in rows]}


@router.post("/projects", status_code=201)
def create_project(payload: ProjectCreate, request: Request):
    if not payload.name.strip():
        raise HTTPException(status_code=422, detail="Project name cannot be blank")
    now, project_id = _now(), uuid.uuid4().hex
    try:
        with _connection(request) as conn:
            conn.execute(
                """INSERT INTO executive_projects
                (id,name,purpose,status,success_metric,next_action,risk,blockers_json,backlog_json,created_at,updated_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (project_id, payload.name.strip(), payload.purpose, payload.status,
                 payload.success_metric, payload.next_action, payload.risk,
                 json.dumps(payload.blockers, ensure_ascii=False),
                 json.dumps(payload.backlog, ensure_ascii=False), now, now),
            )
            row = conn.execute("SELECT * FROM executive_projects WHERE id=?", (project_id,)).fetchone()
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="A project with this name already exists") from exc
    return {"project": _project(row)}


@router.patch("/projects/{project_id}")
def update_project(project_id: str, payload: ProjectUpdate, request: Request):
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No project fields supplied")
    for field in ("blockers", "backlog"):
        if field in changes and changes[field] is not None:
            changes[field + "_json"] = json.dumps(changes.pop(field), ensure_ascii=False)
    changes = {key: value for key, value in changes.items() if value is not None}
    if not changes:
        raise HTTPException(status_code=400, detail="No valid project fields supplied")
    if "name" in changes:
        changes["name"] = changes["name"].strip()
        if not changes["name"]:
            raise HTTPException(status_code=422, detail="Project name cannot be blank")
    changes["updated_at"] = _now()
    assignments = ", ".join(f"{key}=?" for key in changes)
    try:
        with _connection(request) as conn:
            cur = conn.execute(
                f"UPDATE executive_projects SET {assignments} WHERE id=?",
                (*changes.values(), project_id),
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Project not found")
            row = conn.execute("SELECT * FROM executive_projects WHERE id=?", (project_id,)).fetchone()
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=409, detail="A project with this name already exists") from exc
    return {"project": _project(row)}


@router.get("/tasks")
def list_tasks(request: Request, status: TaskStatus | None = None, project_id: str | None = None):
    query = """SELECT t.*, p.name AS project_name FROM executive_tasks t
               LEFT JOIN executive_projects p ON p.id=t.project_id"""
    clauses, params = [], []
    if status:
        clauses.append("t.status=?"); params.append(status)
    if project_id:
        clauses.append("t.project_id=?"); params.append(project_id)
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY CASE WHEN t.due_date='' THEN 1 ELSE 0 END, t.due_date, t.created_at DESC"
    with _connection(request) as conn:
        rows = conn.execute(query, params).fetchall()
    return {"tasks": [dict(row) for row in rows]}


@router.post("/tasks", status_code=201)
def create_task(payload: TaskCreate, request: Request):
    if not payload.title.strip():
        raise HTTPException(status_code=422, detail="Task title cannot be blank")
    due = _validate_date(payload.due_date)
    now, task_id = _now(), "task_" + uuid.uuid4().hex[:16]
    try:
        with _connection(request) as conn:
            conn.execute(
                """INSERT INTO executive_tasks
                (id,project_id,title,description,status,due_date,created_at,updated_at,completed_at)
                VALUES (?,?,?,?,?,?,?,?,?)""",
                (task_id, payload.project_id, payload.title.strip(), payload.description,
                 "open", due, now, now, ""),
            )
            row = conn.execute(
                """SELECT t.*, p.name AS project_name FROM executive_tasks t
                LEFT JOIN executive_projects p ON p.id=t.project_id WHERE t.id=?""", (task_id,)
            ).fetchone()
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=404, detail="Project not found") from exc
    return {"task": dict(row)}


@router.patch("/tasks/{task_id}")
def update_task(task_id: str, payload: TaskUpdate, request: Request):
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No task fields supplied")
    changes = {key: value for key, value in changes.items() if value is not None}
    if "title" in changes:
        changes["title"] = changes["title"].strip()
        if not changes["title"]:
            raise HTTPException(status_code=422, detail="Task title cannot be blank")
    if "due_date" in changes:
        changes["due_date"] = _validate_date(changes["due_date"])
    if "project_id" in changes and changes["project_id"] == "":
        changes["project_id"] = None
    if "status" in changes:
        changes["completed_at"] = _now() if changes["status"] == "done" else ""
    if not changes:
        raise HTTPException(status_code=400, detail="No valid task fields supplied")
    changes["updated_at"] = _now()
    assignments = ", ".join(f"{key}=?" for key in changes)
    try:
        with _connection(request) as conn:
            cur = conn.execute(
                f"UPDATE executive_tasks SET {assignments} WHERE id=?",
                (*changes.values(), task_id),
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Task not found")
            row = conn.execute(
                """SELECT t.*, p.name AS project_name FROM executive_tasks t
                LEFT JOIN executive_projects p ON p.id=t.project_id WHERE t.id=?""", (task_id,)
            ).fetchone()
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=404, detail="Project not found") from exc
    return {"task": dict(row)}


@router.get("/decisions")
def list_decisions(request: Request):
    with _connection(request) as conn:
        rows = conn.execute("SELECT * FROM executive_decisions ORDER BY updated_at DESC").fetchall()
    return {"decisions": [dict(row) for row in rows]}


@router.post("/decisions", status_code=201)
def create_decision(payload: DecisionCreate, request: Request):
    if not payload.title.strip():
        raise HTTPException(status_code=422, detail="Decision title cannot be blank")
    now, decision_id = _now(), "decision_" + uuid.uuid4().hex[:16]
    try:
        with _connection(request) as conn:
            conn.execute(
                """INSERT INTO executive_decisions
                (id,project_id,title,rationale,status,created_at,updated_at)
                VALUES (?,?,?,?,?,?,?)""",
                (decision_id, payload.project_id, payload.title.strip(), payload.rationale,
                 payload.status, now, now),
            )
            row = conn.execute("SELECT * FROM executive_decisions WHERE id=?", (decision_id,)).fetchone()
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=404, detail="Project not found") from exc
    return {"decision": dict(row)}


@router.patch("/decisions/{decision_id}")
def update_decision(decision_id: str, payload: DecisionUpdate, request: Request):
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="No decision fields supplied")
    changes = {key: value for key, value in changes.items() if value is not None}
    if "title" in changes:
        changes["title"] = changes["title"].strip()
        if not changes["title"]:
            raise HTTPException(status_code=422, detail="Decision title cannot be blank")
    if "project_id" in changes and changes["project_id"] == "":
        changes["project_id"] = None
    if not changes:
        raise HTTPException(status_code=400, detail="No valid decision fields supplied")
    changes["updated_at"] = _now()
    assignments = ", ".join(f"{key}=?" for key in changes)
    try:
        with _connection(request) as conn:
            cur = conn.execute(
                f"UPDATE executive_decisions SET {assignments} WHERE id=?",
                (*changes.values(), decision_id),
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Decision not found")
            row = conn.execute("SELECT * FROM executive_decisions WHERE id=?", (decision_id,)).fetchone()
    except sqlite3.IntegrityError as exc:
        raise HTTPException(status_code=404, detail="Project not found") from exc
    return {"decision": dict(row)}
