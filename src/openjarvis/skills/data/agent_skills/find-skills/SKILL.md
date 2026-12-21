---
name: find-skills
description: Reference workflow for discovering skills.sh entries, evaluating their source and risks, and guiding explicit installation through OpenJarvis.
license: Apache-2.0
disable_model_invocation: true
metadata:
  openjarvis:
    version: "1.0.0"
    author: "OpenJarvis"
    tags: [skills, discovery, extensions, security]
---

# Find Skills

Use this skill when the user asks to find a skill, extend an agent's capabilities, or asks whether a reusable workflow exists for a task.

## Discovery workflow

1. Clarify the task domain and the exact capability needed.
2. In an OpenJarvis conversation, call the read-only `skill_find` tool. From a terminal, use `jarvis skill find "specific query"`.
3. Prefer focused queries such as browser automation, pytest debugging, or YouTube SEO.
4. Compare install counts, source repositories, and how closely each skill matches the task. The terminal search may also show best-effort GitHub stars.
5. Treat popularity as a discovery signal only. It is not proof that a skill is safe or high quality.
6. Present the best matches, their purpose, source repository, popularity signals, and the skills.sh page.
7. Never install a skill automatically. Ask the user to approve the exact skill before running an install command.

## Installation and review

OpenJarvis uses its own skill importer and security controls. After the user approves a specific skill, use the generated command:

    jarvis skill install github:<skill-name> --url https://github.com/<owner>/<repo>

Before installation, review the source repository and the complete SKILL.md. Check for:
- Requests for shell execution, filesystem writes, network listeners, or other powerful capabilities.
- Instructions to reveal secrets, environment variables, credentials, or private data.
- Unnecessary scripts, opaque downloads, obfuscated code, or unexpected dependencies.
- Claims of official affiliation that cannot be verified.

OpenJarvis skips a skill's scripts/ directory by default. Do not add --with-scripts unless the user explicitly approves after review. Dangerous capabilities must pass the existing importer confirmation flow; never bypass it for convenience.

## Reporting

Distinguish facts from judgments:
- Report install counts and any available GitHub stars as observed values, not guarantees.
- Treat source owner names as unverified metadata, not proof of official affiliation.
- State when star counts or other metadata are unavailable.
- Explain why a skill matches the task and note relevant risks.
- If no suitable skill is found, say so and offer to complete the task with existing capabilities.

## Boundaries

- Discovery is read-only.
- Installation is a separate, user-approved action.
- Do not execute downloaded scripts during discovery.
- Do not claim a skill was installed unless the importer confirms success.
