# Jarvis Executive Center

The executive tracker is now integrated into the OpenJarvis FastAPI server and React frontend on the feature branch.

## Frontend
- Open the **Executive Center** item in the left navigation, or go to `/executive`.
- View project status, task counts, overdue tasks, and pending decisions.
- Daily Review panel highlights overdue and due-today work, blockers, and a suggested focus list sorted from open tasks.
- Add projects and tasks; associate tasks with projects; set task due dates; mark tasks complete.
- Update project status and decision status (`proposed`, `accepted`, `rejected`, `revisit`) directly in the UI.
- The page uses the existing `apiFetch` client so local API URL and Bearer-key settings are respected.

## API
- `GET /v1/executive/export` — portable JSON snapshot of all projects, tasks, and decisions (schema version + export timestamp); read-only, suitable for backup.
- `GET /v1/executive/summary`
- `GET /v1/executive/review` — deterministic daily review: overdue and due-today tasks, blocked projects, active project next actions, pending decisions, and top open tasks. This endpoint surfaces existing data; it does not use an LLM or autonomously choose a plan.
- `GET /v1/executive/projects`
- `POST /v1/executive/projects`
- `PATCH /v1/executive/projects/{project_id}`
- `GET /v1/executive/tasks` (optional `status` and `project_id` filters)
- `POST /v1/executive/tasks`
- `PATCH /v1/executive/tasks/{task_id}`
- `GET /v1/executive/decisions`
- `POST /v1/executive/decisions`
- `PATCH /v1/executive/decisions/{decision_id}`

## Storage
SQLite database at OpenJarvis' configured data directory as `executive.sqlite3`. For tests or embedding apps, set `app.state.executive_db_path` to override the location. The tables are created lazily and use foreign keys, status constraints, date validation, unique case-insensitive project names, and parameterized SQL for user-supplied values.

## Seed the known portfolio

With the server running, seed the four projects recorded in the repo's portfolio file. Existing project names are skipped (case-insensitive); no project data is overwritten.

```bash
python tools/seed_executive_projects.py
```

Set `JARVIS_API_URL` to use another server and `OPENJARVIS_API_KEY` when API authentication is enabled. The script uses Python standard library only.

## Test
Run the focused suite:
```bash
pytest tests/server/test_executive_routes.py -q
```

## Honest scope
The executive center tracks projects/tasks and decisions; it is not yet an autonomous agent runner. Scheduled reviews, notifications, AI recommendations, external calendar/WhatsApp, auth-specific roles, data sync, and delete/archival controls are later work. Existing OpenJarvis server authentication middleware applies to API requests when configured.
