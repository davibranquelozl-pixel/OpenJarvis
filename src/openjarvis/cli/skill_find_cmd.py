"""Discover community agent skills through the skills.sh search API.

Discovery is read-only. Installation remains an explicit, separate action and
uses OpenJarvis' existing GitHub resolver, parser, importer, and trust checks.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

import click
import httpx
from rich.console import Console
from rich.table import Table
from rich.text import Text

SKILLS_SEARCH_URL = "https://skills.sh/api/search"
GITHUB_REPO_URL = "https://api.github.com/repos/"
SKILLS_SITE_URL = "https://skills.sh"
_OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
_REPO_RE = re.compile(r"^[A-Za-z0-9_.-]{1,100}$")
_SKILL_NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9]|-(?!-))*[a-z0-9]$|^[a-z0-9]$")


def _repo_from_result(item: dict[str, Any]) -> tuple[str, str] | None:
    """Return a validated owner/repo pair from an API result."""
    source = item.get("source")
    slug = item.get("id")
    candidate = source if isinstance(source, str) and source else ""
    if not candidate and isinstance(slug, str):
        parts = slug.strip("/").split("/")
        candidate = "/".join(parts[:2]) if len(parts) >= 3 else ""
    parts = candidate.split("/")
    if (
        len(parts) != 2
        or not _OWNER_RE.fullmatch(parts[0])
        or not _REPO_RE.fullmatch(parts[1])
        or parts[1] in {".", ".."}
    ):
        return None
    return parts[0], parts[1]


def _skill_name_from_result(
    name: Any, identifier: Any, owner: str, repo: str
) -> str | None:
    """Resolve the OpenJarvis skill name, falling back to the registry slug."""
    if (
        isinstance(name, str)
        and len(name.strip()) <= 64
        and _SKILL_NAME_RE.fullmatch(name.strip())
    ):
        return name.strip()
    if isinstance(identifier, str):
        parts = identifier.split("/")
        if (
            len(parts) == 3
            and parts[0] == owner
            and parts[1] == repo
            and len(parts[2]) <= 64
            and _SKILL_NAME_RE.fullmatch(parts[2])
        ):
            return parts[2]
    return None


def _fetch_repo_stars(client: httpx.Client, owner: str, repo: str) -> int | None:
    """Fetch public GitHub star count; failure never blocks discovery."""
    try:
        response = client.get(
            f"{GITHUB_REPO_URL}{owner}/{repo}",
            headers={"Accept": "application/vnd.github+json"},
            timeout=2.0,
        )
        if response.status_code != 200:
            return None
        value = response.json().get("stargazers_count")
        return value if type(value) is int and value >= 0 else None
    except (httpx.HTTPError, ValueError, TypeError, AttributeError):
        return None


def _format_count(value: int | None) -> str:
    if value is None:
        return "unavailable"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if value >= 1_000:
        return f"{value / 1_000:.1f}K"
    return str(value)


@click.command("find")
@click.argument("query")
@click.option("--owner", default="", help="Limit results to a GitHub owner.")
@click.option(
    "--limit",
    type=click.IntRange(1, 25),
    default=10,
    show_default=True,
    help="Maximum number of results to display (1-25).",
)
def find_skills(query: str, owner: str, limit: int) -> None:
    """Find community skills on skills.sh without installing anything."""
    query = query.strip()
    if len(query) < 2:
        raise click.BadParameter("Query must contain at least 2 characters.")

    if owner and not _OWNER_RE.fullmatch(owner.strip()):
        raise click.BadParameter("--owner must be a valid GitHub owner name.")
    owner = owner.strip()

    console = Console()
    try:
        with httpx.Client(timeout=httpx.Timeout(10.0, connect=5.0)) as client:
            response = client.get(
                SKILLS_SEARCH_URL,
                params={
                    "q": query,
                    "limit": limit,
                    **({"owner": owner} if owner else {}),
                },
                headers={"Accept": "application/json"},
            )
            response.raise_for_status()
            payload = response.json()
            items = payload.get("skills") if isinstance(payload, dict) else None
            if not isinstance(items, list):
                raise click.ClickException(
                    "The skills.sh search response did not contain a skills list."
                )

            results: list[dict[str, Any]] = []
            for item in items:
                if not isinstance(item, dict):
                    continue
                name = item.get("name")
                slug = item.get("id")
                repo_pair = _repo_from_result(item)
                if not repo_pair:
                    continue
                skill_name = _skill_name_from_result(
                    name, slug, repo_pair[0], repo_pair[1]
                )
                if not skill_name:
                    continue
                display_name = (
                    re.sub(
                        r"\s+",
                        " ",
                        re.sub(r"[\x00-\x1f\x7f]", " ", name),
                    ).strip()[:80]
                    if isinstance(name, str) and name.strip()
                    else skill_name
                )
                installs = item.get("installs", 0)
                if type(installs) is not int or installs < 0:
                    installs = 0
                results.append(
                    {
                        "name": skill_name,
                        "display_name": display_name,
                        "slug": slug if isinstance(slug, str) else "",
                        "owner": repo_pair[0],
                        "repo": repo_pair[1],
                        "installs": installs,
                    }
                )

            results = results[:limit]
            if not results:
                console.print(f"No skills found for {query!r}.", markup=False)
                return

            # Avoid a burst of GitHub metadata requests for large result sets.
            stars_by_repo: dict[str, int | None] = {}
            for item in results:
                key = f"{item['owner']}/{item['repo']}"
                if key not in stars_by_repo:
                    stars_by_repo[key] = (
                        _fetch_repo_stars(client, item["owner"], item["repo"])
                        if len(stars_by_repo) < 5
                        else None
                    )

    except httpx.HTTPError as exc:
        raise click.ClickException(f"Could not reach skills.sh: {exc}") from exc
    except ValueError as exc:
        raise click.ClickException(f"Invalid response from skills.sh: {exc}") from exc

    table = Table(title=Text(f"Skills.sh results for {query!r}"))
    table.add_column("Skill", style="cyan")
    table.add_column("Installs", justify="right")
    table.add_column("GitHub stars", justify="right")
    table.add_column("Publisher")
    for item in results:
        owner_name = item["owner"]
        stars = stars_by_repo.get(f"{owner_name}/{item['repo']}")
        publisher = owner_name
        table.add_row(
            Text(item["display_name"]),
            _format_count(item["installs"]),
            _format_count(stars),
            Text(publisher),
        )
    console.print(table)
    console.print(
        "\nPopularity and source names are not security guarantees. "
        "Review a skill's instructions and requested capabilities before installing.",
        markup=False,
    )
    console.print("\nInstall only after review:", markup=False)
    for item in results:
        source = f"{item['owner']}/{item['repo']}"
        console.print(
            f"  jarvis skill install github:{item['name']} "
            f"--url https://github.com/{source}",
            markup=False,
        )
        slug = item["slug"].strip("/")
        slug_parts = slug.split("/")
        if (
            len(slug_parts) == 3
            and slug_parts[0] == item["owner"]
            and slug_parts[1] == item["repo"]
            and _SKILL_NAME_RE.fullmatch(slug_parts[2])
        ):
            safe_slug = quote(slug, safe="/-")
            console.print(f"    {SKILLS_SITE_URL}/{safe_slug}", markup=False)
    console.print(
        "\nOpenJarvis skips scripts by default and applies its existing "
        "capability/trust checks during import.",
        markup=False,
    )


__all__ = ["find_skills"]
