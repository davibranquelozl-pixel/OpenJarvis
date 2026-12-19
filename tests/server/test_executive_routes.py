"""Tests for the Jarvis executive project/task API."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from openjarvis.server.executive_routes import router


def make_client(tmp_path):
    app = FastAPI()
    app.state.executive_db_path = tmp_path / "executive.sqlite3"
    app.include_router(router)
    return TestClient(app)


def test_project_task_crud_and_summary(tmp_path):
    client = make_client(tmp_path)
    project_resp = client.post("/v1/executive/projects", json={
        "name": "Jarvis", "purpose": "Executive assistant", "status": "active",
        "next_action": "Build dashboard", "blockers": ["Frontend integration"],
    })
    assert project_resp.status_code == 201
    project = project_resp.json()["project"]
    assert project["name"] == "Jarvis"
    assert project["blockers"] == ["Frontend integration"]

    task_resp = client.post("/v1/executive/tasks", json={
        "title": "Wire executive UI", "project_id": project["id"], "due_date": "2099-01-01",
    })
    assert task_resp.status_code == 201
    task = task_resp.json()["task"]
    assert task["project_name"] == "Jarvis"

    summary = client.get("/v1/executive/summary").json()
    assert summary["total_projects"] == 1
    assert summary["open_tasks"] == 1
    assert summary["overdue_tasks"] == 0

    updated = client.patch(f"/v1/executive/tasks/{task['id']}", json={"status": "done"})
    assert updated.status_code == 200
    assert updated.json()["task"]["completed_at"]

    summary = client.get("/v1/executive/summary").json()
    assert summary["open_tasks"] == 0


def test_duplicate_project_conflict_and_bad_due_date(tmp_path):
    client = make_client(tmp_path)
    assert client.post("/v1/executive/projects", json={"name": "Mahoraga"}).status_code == 201
    assert client.post("/v1/executive/projects", json={"name": "mahoraga"}).status_code == 409
    assert client.post("/v1/executive/tasks", json={"title": "bad date", "due_date": "tomorrow"}).status_code == 422


def test_reject_whitespace_only_project_and_task_names(tmp_path):
    client = make_client(tmp_path)
    assert client.post("/v1/executive/projects", json={"name": "   "}).status_code == 422
    assert client.post("/v1/executive/tasks", json={"title": "\t "}).status_code == 422
    project = client.post("/v1/executive/projects", json={"name": "Valid"}).json()["project"]
    assert client.patch(f"/v1/executive/projects/{project['id']}", json={"name": "  "}).status_code == 422
    task = client.post("/v1/executive/tasks", json={"title": "Valid task"}).json()["task"]
    assert client.patch(f"/v1/executive/tasks/{task['id']}", json={"title": "  "}).status_code == 422


def test_task_filter_and_missing_project(tmp_path):
    client = make_client(tmp_path)
    assert client.post("/v1/executive/tasks", json={"title": "orphan", "project_id": "invalid"}).status_code == 404
    client.post("/v1/executive/tasks", json={"title": "first"})
    client.post("/v1/executive/tasks", json={"title": "second"})
    response = client.get("/v1/executive/tasks?status=open")
    assert response.status_code == 200
    assert len(response.json()["tasks"]) == 2


def test_project_update_and_decision_log(tmp_path):
    client = make_client(tmp_path)
    project = client.post("/v1/executive/projects", json={"name": "OpenGym"}).json()["project"]
    patched = client.patch(f"/v1/executive/projects/{project['id']}", json={
        "status": "active", "next_action": "Add workout log",
    })
    assert patched.status_code == 200
    assert patched.json()["project"]["status"] == "active"

    decision = client.post("/v1/executive/decisions", json={
        "title": "Use local-first storage", "project_id": project["id"],
        "rationale": "Privacy and offline support", "status": "proposed",
    })
    assert decision.status_code == 201
    listed = client.get("/v1/executive/decisions")
    assert listed.status_code == 200
    assert listed.json()["decisions"][0]["title"] == "Use local-first storage"
    assert client.get("/v1/executive/summary").json()["pending_decisions"] == 1


def test_decision_update_status_rationale_and_blank_title_validation(tmp_path):
    client = make_client(tmp_path)
    assert client.post("/v1/executive/decisions", json={"title": "   "}).status_code == 422
    decision = client.post("/v1/executive/decisions", json={"title": "Choose MVP"}).json()["decision"]
    response = client.patch(f"/v1/executive/decisions/{decision['id']}", json={
        "status": "accepted", "rationale": "Ship the reliable core first",
    })
    assert response.status_code == 200
    assert response.json()["decision"]["status"] == "accepted"
    assert response.json()["decision"]["rationale"] == "Ship the reliable core first"
    assert client.patch(f"/v1/executive/decisions/{decision['id']}", json={"title": "  "}).status_code == 422
    assert client.patch("/v1/executive/decisions/not-found", json={"status": "revisit"}).status_code == 404


def test_daily_review_surfaces_overdue_due_today_blockers_and_focus(tmp_path):
    client = make_client(tmp_path)
    project = client.post("/v1/executive/projects", json={
        "name": "Jarvis", "status": "blocked", "next_action": "Resolve API issue",
        "blockers": ["API auth"],
    }).json()["project"]
    client.post("/v1/executive/tasks", json={
        "title": "Late task", "project_id": project["id"], "due_date": "2000-01-01",
    })
    client.post("/v1/executive/tasks", json={
        "title": "Focus task", "project_id": project["id"],
    })
    review = client.get("/v1/executive/review")
    assert review.status_code == 200
    data = review.json()
    assert data["overdue"][0]["title"] == "Late task"
    assert data["blocked_projects"][0]["blockers"] == ["API auth"]
    assert data["suggested_focus"][0]["title"] == "Late task"
    assert data["principle"].startswith("Pick one high-impact")



def test_export_returns_portable_snapshot_with_all_record_types(tmp_path):
    client = make_client(tmp_path)
    project = client.post("/v1/executive/projects", json={"name": "Jarvis"}).json()["project"]
    client.post("/v1/executive/tasks", json={"title": "Review PR", "project_id": project["id"]})
    client.post("/v1/executive/decisions", json={"title": "Keep local-first", "project_id": project["id"]})

    response = client.get("/v1/executive/export")
    assert response.status_code == 200
    snapshot = response.json()
    assert snapshot["schema_version"] == 1
    assert snapshot["exported_at"]
    assert snapshot["projects"][0]["name"] == "Jarvis"
    assert snapshot["tasks"][0]["title"] == "Review PR"
    assert snapshot["decisions"][0]["title"] == "Keep local-first"
