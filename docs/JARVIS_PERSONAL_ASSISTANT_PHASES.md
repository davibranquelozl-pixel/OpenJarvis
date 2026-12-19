# Personal Jarvis — execution phases

## Goal
Turn OpenJarvis into a reliable personal executive assistant before adding autonomy. Prioritize a dependable local-first core, clear permissions, observable actions, and recovery over a large feature list.

## Phase 0 — Stable base (gate)
- Executive Center routes registered in the FastAPI app.
- SQLite project/task/decision persistence.
- Dashboard and deterministic Daily Review.
- Project/task creation, task completion and deadlines; decision status updates.
- Focused server tests, Python lint/format, frontend TypeScript build, CI and a clean PR merge.
- Backup/export and documented local setup.

**Acceptance:** focused tests + repository CI pass; frontend build succeeds; running app can create, reload, and update data across restart; API auth behaves as configured.

## Phase 1 — User-controlled assistant
- Unified settings for model/provider selection and local/cloud preference.
- Provider adapter interface; GPT and Claude as optional cloud providers, local provider as a separately configured option.
- Chat history and memory with explicit controls, source references, export and deletion workflow.
- Tool registry with typed schemas, capability scopes, and confirmation gates for consequential actions.
- Action log showing requested action, arguments, result, and failure.

**Acceptance:** provider can be swapped without changing the UI; unsupported providers fail clearly; no tool runs outside its declared scope.

## Phase 2 — Useful automations
- Daily and weekly reviews from persisted tasks/projects.
- Reminders that can be disabled, snoozed, and inspected.
- Calendar read-only first; write actions only after explicit confirmation.
- Android bridge starts read-only, then user-approved actions; voice commands show a confirmation for messages, purchases, account changes, or destructive actions.
- WhatsApp integration begins read-only and avoids bulk messaging.

**Acceptance:** user can pause automations, inspect logs, revoke access, and recover from failures.

## Phase 3 — Personal dashboard and deploy
- PWA with offline-safe shell and local data access.
- Briefing modules for weather, news, currency, sports and personal priorities, each with timestamps and source links.
- Health and schedule context only as user-provided/authorized data; avoid medical claims.
- Deployment options documented; default local/private, secure secrets and backups.

**Acceptance:** installable client, authenticated API, reproducible deployment, documented backup/restore and security review.

## Non-goals until core is stable
- Autonomous spending, sending messages without review, irreversible account changes, opaque background agents, or pretending plans have executed.
- Multi-agent complexity before one assistant reliably works.
