from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SHARED_SKILLS = sorted(REPO_ROOT.glob("skills/*/SKILL.md"))


@pytest.mark.parametrize(("claude_tool", "codex_tool"), [("AskUserQuestion", "request_user_input"), ("WebSearch", "web_search")])
@pytest.mark.parametrize("path", SHARED_SKILLS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_steps_name_the_codex_tool_too(path, claude_tool, codex_tool):
    text = path.read_text(encoding="utf-8")
    if claude_tool not in text:
        pytest.skip(f"no {claude_tool} step")

    assert codex_tool in text, (
        f"{path.relative_to(REPO_ROOT)}: skills/ also installs into Codex through npx skills add; "
        f"name {codex_tool} next to {claude_tool}, e.g. 'Use {claude_tool} in Claude Code or {codex_tool} in Codex when available'"
    )
