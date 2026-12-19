# Jarvis Executive System — Personal Projects & Execution

## Purpose
Create a reliable executive layer for Jarvis that tracks goals, projects, decisions, next actions, blockers, and actual outcomes. Start with a lightweight, local-first foundation; do not claim autonomous execution or persistent tracking until storage and workflows are connected and tested.

## Operating principles
- Truth over reassurance; label facts, estimates, plans, and completed work distinctly.
- Execution over planning: every active project must have one concrete next action.
- Limit active priorities; keep backlog visible but separate.
- Protect school, sleep, health, training, and age-appropriate development.
- Propose changes proactively, but execute only within granted scope and permissions.
- Require confirmation for irreversible actions, spending, publishing, or exposing private data.
- Record evidence for implementation, tests, deployments, and outcomes.

## Portfolio
1. **Jarvis / OpenJarvis** — executive assistant, memory, project tracking, tool orchestration, daily briefing.
2. **Bat Academy** — validate a repeatable affiliate sales funnel; test creative and landing-page hypotheses with small, measurable experiments.
3. **OpenGym AI** — build a usable workout-tracking MVP before expanding AI features; prioritize reliable logging, history, and data-backed recommendations.
4. **Projeto Mahoraga** — sustainable physical, intellectual, emotional, social, and financial development; track habits and progress without obsessive scoring.

## Project record template
For every project maintain:
- Name and purpose
- Status: idea / planned / active / blocked / shipped / paused
- Desired outcome and success metric
- Current evidence / verified state
- Constraints, risks, and dependencies
- Last meaningful update
- One next action (small, concrete, owner, due date if useful)
- Backlog items (separate from next action)
- Decision log and changes in direction

## Daily executive check-in
1. Show local date and time.
2. Review today's fixed commitments, sleep, school, health, and training.
3. Surface at most 3 high-value priorities.
4. Identify one next action for the most important active project.
5. Check blockers and overdue tasks; recommend a realistic correction.
6. End with a short execution list, not another large plan.

## Weekly review
- What was actually completed? Link evidence when possible.
- What measurable progress occurred?
- What failed, and what did the evidence teach?
- Which project deserves focus next week?
- Pause or reduce initiatives that are competing for time without progress.
- Set 1–3 outcomes for the next week.

## Dashboard sections
- Today's priorities and commitments
- Active projects, status, next action, blocker
- Progress metrics and recent wins (verified only)
- Decisions awaiting user approval
- Risks, deadlines, and alerts
- Backlog / ideas (not active commitments)

## Implementation roadmap
### Phase 1 — Reliable foundation
- Adopt this portfolio and project-record structure.
- Establish a single source of truth for tasks and project state.
- Define manual check-in and weekly review workflows.
- Keep history and decision log; avoid duplicate task lists.

### Phase 2 — Persistence and interface
- Choose and implement local storage/database.
- Add project/task CRUD, search, due dates, status, and change history.
- Build a responsive dashboard and export/backup.
- Add tests for persistence, edits, and data recovery.

### Phase 3 — AI and integrations
- Connect GPT/Claude through a provider abstraction with explicit privacy and cost controls.
- Let AI summarize, prioritize, draft plans, and propose task updates.
- Require user confirmation for material changes and external actions.
- Integrate Android/voice/calendar only after the core data model is stable.

### Phase 4 — Automation and accountability
- Notifications and scheduled briefings with opt-in.
- Detect stale projects, overdue tasks, and conflicting priorities.
- Report completed actions with evidence and failures honestly.

## Definition of done for a functional executive tracker
- Projects and tasks persist after restart.
- User can create, edit, complete, pause, and search records.
- Dashboard shows correct statuses and next actions.
- Data can be exported and restored.
- Automated tests cover core CRUD and persistence.
- AI-generated updates are clearly marked and confirmable.
- No claim of deployment or external integration without verified evidence.

## Initial focus rule
Start with Jarvis executive tracking as the operating layer. Keep Bat Academy experiments small and measurable; build OpenGym AI around a usable MVP; let Mahoraga protect the sustainable routine that supports all work. Avoid pursuing all four at full intensity simultaneously.
