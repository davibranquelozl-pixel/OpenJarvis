# Discovering skills with skills.sh

OpenJarvis includes two read-only discovery paths for the public skills.sh directory: the agent-callable `skill_find` tool in supported conversations, and the `jarvis skill find` terminal command.

## Search

    # Search the public directory
    jarvis skill find "browser automation"

    # Narrow to one GitHub publisher
    jarvis skill find "React performance" --owner vercel-labs

    # Show more matches (maximum 25)
    jarvis skill find "testing" --limit 20

Both paths query `https://skills.sh/api/search` and display registry install counts and GitHub source repositories. The terminal command also makes best-effort star lookups for at most five distinct repositories, with a short timeout; the agent tool avoids those extra requests. The agent tool is available when skills are enabled and the active agent supports tools. It does not download or install skill code.

Install counts are popularity signals only. They do not certify a skill's safety, quality, or compatibility.

## Install only after review

Search does not install anything. Review the skill page and source repository, then explicitly approve the exact skill before using the generated command:

    jarvis skill install github:<skill-name> --url https://github.com/<owner>/<repo>

The existing OpenJarvis importer parses the skill's SKILL.md, checks its declared capabilities, and requires confirmation for dangerous capabilities from unreviewed sources. The scripts/ directory is skipped by default. Do not enable script import unless you have reviewed and approved those files.

For reproducible and safer operation:

1. Inspect the complete skill instructions and any referenced files.
2. Check for requests to expose credentials, run arbitrary shell commands, write outside the skill directory, or download opaque executables.
3. Verify that the skill's source repository and publisher match the listing.
4. Install one skill at a time and test it with least-privilege tool permissions.
5. Remove it with jarvis skill remove <name> if it is unnecessary or behaves unexpectedly.

## Bundled Find Skills agent skill

The repository also includes a bundled reference workflow at `src/openjarvis/skills/data/agent_skills/find-skills/SKILL.md`. It is marked non-invocable because discovery is performed by the dedicated `skill_find` tool, not by trying to execute a documentation-only skill as a pipeline.

The integration does not silently run npx skills add or install Node.js packages. OpenJarvis uses its own Python skill importer and existing trust/capability controls.
