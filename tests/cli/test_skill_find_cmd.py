"""Tests for the skills.sh-backed jarvis skill find command."""
from __future__ import annotations

from unittest.mock import patch

from click.testing import CliRunner

from openjarvis.cli import cli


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


def test_find_help_is_registered_under_skill():
    result = CliRunner().invoke(cli, ["skill", "find", "--help"])
    assert result.exit_code == 0
    assert "--owner" in result.output
    assert "--limit" in result.output


def test_find_shows_results_and_safe_install_command():
    payload = {
        "skills": [
            {
                "id": "vercel-labs/agent-skills/react-best-practices",
                "name": "react-best-practices",
                "installs": 12500,
                "source": "vercel-labs/agent-skills",
            }
        ]
    }
    with patch(
        "openjarvis.cli.skill_find_cmd.httpx.Client.get",
        side_effect=[
            _Response(payload),
            _Response({"stargazers_count": 2300}),
        ],
    ):
        result = CliRunner().invoke(cli, ["skill", "find", "react performance"])
    assert result.exit_code == 0, result.output
    assert "react-best-practices" in result.output
    assert "12.5K" in result.output
    assert "2.3K" in result.output
    assert "jarvis skill install github:react-best-practices" in result.output
    assert "Popularity and source names" in result.output


def test_find_ignores_malformed_results_and_handles_empty_search():
    with patch(
        "openjarvis.cli.skill_find_cmd.httpx.Client.get",
        return_value=_Response({"skills": [{"name": "bad", "id": "../bad"}]}),
    ):
        result = CliRunner().invoke(cli, ["skill", "find", "unknown skill"])
    assert result.exit_code == 0, result.output
    assert "No skills found" in result.output


def test_find_rejects_short_query_without_network():
    with patch("openjarvis.cli.skill_find_cmd.httpx.Client.get") as request:
        result = CliRunner().invoke(cli, ["skill", "find", "x"])
    assert result.exit_code != 0
    assert "at least 2 characters" in result.output
    request.assert_not_called()


def test_find_rejects_invalid_owner_without_network():
    with patch("openjarvis.cli.skill_find_cmd.httpx.Client.get") as request:
        result = CliRunner().invoke(
            cli, ["skill", "find", "browser automation", "--owner", "../bad"]
        )
    assert result.exit_code != 0
    assert "valid GitHub owner" in result.output
    request.assert_not_called()


def test_find_skips_skill_names_that_cannot_be_safely_installed():
    payload = {
        "skills": [
            {
                "id": "untrusted/publisher/bad;echo",
                "name": "bad; echo compromised",
                "installs": 5000,
                "source": "untrusted/publisher",
            }
        ]
    }
    with patch(
        "openjarvis.cli.skill_find_cmd.httpx.Client.get",
        return_value=_Response(payload),
    ):
        result = CliRunner().invoke(cli, ["skill", "find", "security tool"])
    assert result.exit_code == 0, result.output
    assert "No skills found" in result.output
    assert "compromised" not in result.output


def test_bundled_find_skill_is_visible_in_skill_list():
    result = CliRunner().invoke(cli, ["skill", "list"])
    assert result.exit_code == 0, result.output
    assert "find-skills" in result.output


def test_find_uses_registry_slug_when_display_name_is_not_installable():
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
        "openjarvis.cli.skill_find_cmd.httpx.Client.get",
        side_effect=[
            _Response(payload),
            _Response({"stargazers_count": 100}),
        ],
    ):
        result = CliRunner().invoke(cli, ["skill", "find", "React Native"])
    assert result.exit_code == 0, result.output
    assert "React Native" in result.output
    assert "jarvis skill install github:react-native" in result.output
