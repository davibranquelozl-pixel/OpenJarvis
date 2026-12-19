# OpenGym AI — MVP build specification

## Product objective
An installable workout log that reliably records training and exposes progress history. AI is an assistant layer, not the source of truth for workout records.

## MVP user flows
1. Create a local profile and choose units/preferences.
2. Build or select a training session from an exercise library.
3. Log sets: load, reps, RIR/RPE optional, notes, and timestamp.
4. Finish a session and see volume, duration, exercise history, and PR candidates.
5. Review progress by exercise and muscle group over a selectable time range.
6. Export and restore workout data.
7. Ask the AI about logged history; it must cite the user's records and distinguish missing data from inference.

## Data model
- User: id, display name, settings, created_at.
- Exercise: id, name, muscle groups, equipment, movement pattern, instructions, substitutions.
- Workout template: id, title, ordered exercises, optional target sets/reps.
- Workout session: id, template_id, start/end, notes, status.
- Set record: id, session_id, exercise_id, order, load, reps, optional RIR/RPE, timestamp.
- Body/performance measurements: optional user-entered measurement, unit, date, note; never mandatory.
- AI conversation: provider, prompt context references, response, timestamp; no secrets in records.

## Architecture
- MVP: responsive PWA, TypeScript UI, local-first database/storage abstraction, versioned export/import.
- Repository/service layer separates UI from storage; API adapter allows later cloud sync.
- AI provider interface supports OpenAI and Anthropic adapters and a configurable local provider; keep keys in server-side environment/config, never frontend source.
- Sync later: user identity, server database, conflict strategy, encrypted transport, backup/restore, delete account/data workflow.
- Authentication and cloud sync are a separate phase from offline single-user MVP.

## Safety and quality rules
- Recommendations consider training history, age, recovery, pain/injury reports and user goals; do not diagnose.
- No automatic aggressive cutting, extreme volume, or medical/hormonal advice.
- Pain or concerning symptoms should trigger a conservative stop/seek-qualified-help message.
- Keep logging friction low; no mandatory daily bodyweight or calorie tracking.

## Build order
1. App shell + exercise catalog.
2. Session logging + persistent local history.
3. Exercise history, simple charts, PR rules and export/restore.
4. Responsive installable PWA and tests.
5. AI history Q&A with explicit source context.
6. Auth/sync only after local core is stable.

## Definition of done
A user can record a full workout, close/reopen the app, retrieve the exact records, view progress, export/restore, install the PWA, and see graceful errors when AI is unavailable.
