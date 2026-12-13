"""Read-only skills.sh discovery tool for OpenJarvis agents."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

import httpx

from openjarvis.core.registry import ToolRegistry
from openjarvis.core.types import ToolResult
from openjarvis.tools._stubs import BaseTool, ToolSpec

_SEARCH_URL = "https://skills.sh/api/search"
_OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
_REPO_RE = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")
_SKILL_RE = re.compile(r"^[a-z0-9](?:[a-z0-9]|-(?!-))*[a-z0-9]$|^[a-z0-9]$")


def _count(value: Any) -> str:
    if type(value) is not int or value < 0:
        return "unknown"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 1_000:
        return f"{value / 1_000:.1f}K"
    return str(value)


def _valid_result(item: Any) -> dict[str, Any] | None:
    if not isinstance(item, dict):
        return None
    source = item.get("source")
    identifier = item.get("id")
    if not isinstance(source, str):
        return None
    parts = source.split("/")
    if (
        len(parts) != 2
        or not _OWNER_RE.fullmatch(parts[0])
        or not _REPO_RE.fullmatch(parts[1])
        or parts[1] in {".", ".."}
    ):
        return None

    raw_name = item.get("name")
    name = ""
    if isinstance(raw_name, str):
        candidate = raw_name.strip()
        if len(candidate) <= 64 and _SKILL_RE.fullmatch(candidate):
            name = candidate

    page = ""
    if isinstance(identifier, str):
        segments = identifier.split("/")
        if (
            len(segments) == 3
            and segments[0] == parts[0]
            and segments[1] == parts[1]
            and _SKILL_RE.fullmatch(segments[2])
        ):
            if not name:
                name = segments[2]
            page = "https://skills.sh/" + quote(identifier, safe="/-")

    if not name:
        return None
    display_name = (
        re.sub(
            r"\s+",
            " ",
            re.sub(r"[\x00-\x1f\x7f]", " ", raw_name),
        ).strip()[:80]
        if isinstance(raw_name, str) and raw_name.strip()
        else name
    )
    return {
        "name": name,
        "display_name": display_name,
        "owner": parts[0],
        "repo": parts[1],
        "installs": item.get("installs", 0),
        "page": page,
    }


@ToolRegistry.register("skill_find")
class SkillFindTool(BaseTool):
    """Search skills.sh for reusable agent capabilities. Search only; never install."""

    tool_id = "skill_find"
    is_local = False

    @property
    def spec(self) -> ToolSpec:
        return ToolSpec(
            name="skill_find",
            description=(
                "Find reusable agent skills in the public skills.sh directory. "
                "Use when a user asks for a new capability, reusable workflow, "
                "or a skill recommendation. Returns skill names, GitHub source "
                "repositories, install counts, skills.sh pages, and the exact "
                "OpenJarvis CLI install command. This tool is read-only: NEVER "
                "install a skill automatically. Explain the match and risks, "
                "then wait for the user's explicit approval before installation."
            ),
            parameters={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": (
                            "Focused capability to search for (at least 2 characters)."
                        ),
                    },
                    "owner": {
                        "type": "string",
                        "description": "Optional GitHub owner filter.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of results to return (1-10, default 5).",
                    },
                },
                "required": ["query"],
            },
            category="skill",
            latency_estimate=2.0,
            timeout_seconds=12.0,
            required_capabilities=["network:fetch"],
        )

    def execute(self, **params: Any) -> ToolResult:
        query = params.get("query", "")
        if not isinstance(query, str) or len(query.strip()) < 2:
            return ToolResult(
                tool_name=self.spec.name,
                success=False,
                content="Provide a search query containing at least 2 characters.",
            )
        query = query.strip()[:200]
        owner = params.get("owner", "")
        if owner:
            if not isinstance(owner, str) or not _OWNER_RE.fullmatch(owner.strip()):
                return ToolResult(
                    tool_name=self.spec.name,
                    success=False,
                    content="The owner filter must be a valid GitHub owner name.",
                )
            owner = owner.strip()
        limit = params.get("limit", 5)
        if type(limit) is not int or not 1 <= limit <= 10:
            return ToolResult(
                tool_name=self.spec.name,
                success=False,
                content="Limit must be an integer between 1 and 10.",
            )

        try:
            with httpx.Client(timeout=httpx.Timeout(8.0, connect=4.0)) as client:
                response = client.get(
                    _SEARCH_URL,
                    params={
                        "q": query,
                        "limit": limit,
                        **({"owner": owner} if owner else {}),
                    },
                    headers={"Accept": "application/json"},
                )
                response.raise_for_status()
                payload = response.json()
        except httpx.TimeoutException:
            return ToolResult(
                tool_name=self.spec.name,
                success=False,
                content="The skills.sh search timed out. Try again later.",
            )
        except httpx.HTTPError as exc:
            return ToolResult(
                tool_name=self.spec.name,
                success=False,
                content=f"Could not reach skills.sh: {type(exc).__name__}.",
            )
        except ValueError:
            return ToolResult(
                tool_name=self.spec.name,
                success=False,
                content="skills.sh returned an invalid JSON response.",
            )

        items = payload.get("skills") if isinstance(payload, dict) else None
        if not isinstance(items, list):
            return ToolResult(
                tool_name=self.spec.name,
                success=False,
                content="skills.sh returned an unexpected response format.",
            )

        results = []
        for item in items:
            valid = _valid_result(item)
            if valid is not None:
                results.append(valid)
            if len(results) >= limit:
                break

        if not results:
            return ToolResult(
                tool_name=self.spec.name,
                success=True,
                content=f"No compatible GitHub skills found for {query!r}.",
                metadata={"query": query, "result_count": 0},
            )

        lines = [f"Found {len(results)} compatible skill(s) for {query!r}:"]
        for item in results:
            lines.append(
                f"- {item['display_name']} ({item['name']}) "
                f"— {item['owner']}/{item['repo']} "
                f"— {_count(item['installs'])} installs"
            )
            if item["page"]:
                lines.append(f"  Page: {item['page']}")
            lines.append(
                "  Install after user approval: "
                f"jarvis skill install github:{item['name']} "
                f"--url https://github.com/{item['owner']}/{item['repo']}"
            )
        lines.append(
            "Popularity is not a security audit. Review the complete SKILL.md "
            "and repository before installation. Do not install automatically."
        )
        return ToolResult(
            tool_name=self.spec.name,
            success=True,
            content="\n".join(lines),
            metadata={"query": query, "result_count": len(results)},
        )


__all__ = ["SkillFindTool"]
