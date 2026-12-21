"""Tests for the agent-callable skills.sh discovery tool."""

from __future__ import annotations

from unittest.mock import patch

from openjarvis.tools.skill_find import SkillFindTool


class _Response:
    def __init__(self, payload, status_code: int = 200):
        self._payload = payload
        self.status_code = status_code

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            import httpx

            raise httpx.HTTPStatusError(
                "request failed",
                request=httpx.Request("GET", "https://skills.sh/api/search"),
                response=httpx.Response(self.status_code),
            )


def test_spec_is_read_only_and_requires_network_fetch():
    spec = SkillFindTool().spec
    assert spec.name == "skill_find"
    assert "NEVER install" in spec.description
    assert spec.required_capabilities == ["network:fetch"]
    assert spec.requires_confirmation is False


def test_search_returns_install_counts_and_explicit_install_command():
    payload = {
        "skills": [
            {
                "id": "vercel-labs/skills/find-skills",
                "name": "find-skills",
                "installs": 24531,
                "source": "vercel-labs/skills",
            }
        ]
    }
    with patch(
        "openjarvis.tools.skill_find.httpx.Client.get",
        return_value=_Response(payload),
    ) as request:
        result = SkillFindTool().execute(query="find agent skills", limit=5)

    assert result.success is True
    assert "find-skills" in result.content
    assert "24.5K installs" in result.content
    assert "https://skills.sh/vercel-labs/skills/find-skills" in result.content
    assert (
        "jarvis skill install github:find-skills "
        "--url https://github.com/vercel-labs/skills"
    ) in result.content
    assert "Do not install automatically" in result.content
    assert request.call_args.kwargs["params"]["limit"] == 5


def test_search_applies_owner_filter():
    with patch(
        "openjarvis.tools.skill_find.httpx.Client.get",
        return_value=_Response({"skills": []}),
    ) as request:
        result = SkillFindTool().execute(
            query="browser automation", owner="vercel-labs"
        )
    assert result.success is True
    assert request.call_args.kwargs["params"]["owner"] == "vercel-labs"


def test_search_rejects_invalid_query_and_owner_without_network():
    tool = SkillFindTool()
    with patch("openjarvis.tools.skill_find.httpx.Client.get") as request:
        short = tool.execute(query="x")
        bad_owner = tool.execute(query="browser", owner="../attacker")
    assert short.success is False
    assert bad_owner.success is False
    request.assert_not_called()


def test_search_discards_invalid_slugs_and_malformed_sources():
    payload = {
        "skills": [
            {
                "id": "bad/source/not a valid slug",
                "name": "safe-name; run-shell",
                "installs": 5000,
                "source": "bad/source",
            },
            {
                "id": "bad/source/other",
                "name": "valid-skill",
                "installs": 4,
                "source": "bad/source/../other",
            },
        ]
    }
    with patch(
        "openjarvis.tools.skill_find.httpx.Client.get",
        return_value=_Response(payload),
    ):
        result = SkillFindTool().execute(query="security skill")
    assert result.success is True
    assert result.metadata["result_count"] == 0
    assert "run-shell" not in result.content


def test_search_rejects_out_of_range_limit_without_network():
    with patch("openjarvis.tools.skill_find.httpx.Client.get") as request:
        result = SkillFindTool().execute(query="browser", limit=100)
    assert result.success is False
    request.assert_not_called()


def test_search_handles_network_errors_without_leaking_details():
    import httpx

    with patch(
        "openjarvis.tools.skill_find.httpx.Client.get",
        side_effect=httpx.ConnectError("private host details"),
    ):
        result = SkillFindTool().execute(query="browser automation")
    assert result.success is False
    assert "ConnectError" in result.content
    assert "private host details" not in result.content


def test_search_rejects_owner_with_trailing_hyphen():
    with patch("openjarvis.tools.skill_find.httpx.Client.get") as request:
        result = SkillFindTool().execute(
            query="browser automation", owner="invalid-"
        )
    assert result.success is False
    request.assert_not_called()


def test_search_falls_back_to_valid_slug_for_overlong_display_name():
    payload = {
        "skills": [
            {
                "id": "owner/repo/valid-name",
                "name": "a" * 65,
                "installs": 1,
                "source": "owner/repo",
            }
        ]
    }
    with patch(
        "openjarvis.tools.skill_find.httpx.Client.get",
        return_value=_Response(payload),
    ):
        result = SkillFindTool().execute(query="long name")
    assert result.success is True
    assert result.metadata["result_count"] == 1
    assert "valid-name" in result.content


def test_tool_is_registered_as_a_builtin():
    import openjarvis.tools  # noqa: F401
    from openjarvis.core.registry import ToolRegistry

    assert ToolRegistry.contains("skill_find")


def test_human_readable_name_uses_safe_registry_slug_for_install():
    payload = {
        "skills": [
            {
                "id": "expo/skills/react-native",
                "name": "React Native",
                "installs": 3842,
                "source": "expo/skills",
            }
        ]
    }
    with patch(
        "openjarvis.tools.skill_find.httpx.Client.get",
        return_value=_Response(payload),
    ):
        result = SkillFindTool().execute(query="React Native")
    assert result.success is True
    assert "React Native (react-native)" in result.content
    assert "jarvis skill install github:react-native" in result.content
