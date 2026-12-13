"""Ensure built-in agent instruction skills ship and load with OpenJarvis."""
from pathlib import Path

from openjarvis.skills.loader import discover_skills


def test_find_skills_is_in_bundled_agent_skill_data():
    bundled_dir = (
        Path(__file__).resolve().parents[2]
        / "src"
        / "openjarvis"
        / "skills"
        / "data"
        / "agent_skills"
    )
    manifests = discover_skills(bundled_dir)
    find_skill = next((item for item in manifests if item.name == "find-skills"), None)

    assert find_skill is not None
    assert find_skill.disable_model_invocation is True
    assert "jarvis skill find" in find_skill.markdown_content
    assert "Never install a skill automatically" in find_skill.markdown_content
