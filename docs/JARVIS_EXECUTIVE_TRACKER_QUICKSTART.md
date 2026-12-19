# Jarvis Executive Tracker (local-first)

A small working project/task tracker that runs with Python 3.11+ and the standard library. It is intentionally separate from the OpenJarvis runtime until an integration point is reviewed.

## Quick start

```bash
python tools/jarvis_exec.py dashboard
python tools/jarvis_exec.py add-project "Jarvis" --purpose "Executive assistant and project control" --status active
python tools/jarvis_exec.py add-task "Inspect runtime integration" --project jarvis --due 2026-12-20
python tools/jarvis_exec.py projects
python tools/jarvis_exec.py tasks
python tools/jarvis_exec.py complete task-1
python tools/jarvis_exec.py dashboard
```

The default state file is `~/.jarvis/executive.json`. Set `JARVIS_EXEC_DATA=/path/to/state.json` or pass `--file /path/to/state.json` to use another location.

## Backup and restore

```bash
python tools/jarvis_exec.py export ./backup.json
python tools/jarvis_exec.py import ./backup.json
```

Import replaces the selected state file after validating schema version 1. Keep backups before restoring.

## Tests

```bash
python -m unittest discover -s tests -p "test_jarvis_exec.py" -v
```

## Scope / known limitations

- Local JSON persistence, atomic file replacement, project/task creation and listing, task completion, due-date validation, overdue summary, export/restore.
- No GUI, background scheduler, notifications, GPT/Claude calls, Android bridge, cloud sync, auth, or deployment yet.
- The CLI does not silently run external actions. AI and integrations remain later phases.
