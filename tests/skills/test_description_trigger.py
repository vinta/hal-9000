import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
SHARED_SKILLS = sorted(REPO_ROOT.glob("skills/*/SKILL.md"))
PROJECT_SKILLS = sorted(REPO_ROOT.glob(".agents/skills/*/SKILL.md"))


def frontmatter(path):
    _, block, _ = path.read_text(encoding="utf-8").split("---\n", 2)
    fields = {}
    for line in block.splitlines():
        match = re.match(r"([\w-]+):\s*(.*)$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip("\"'")
    return fields


@pytest.mark.parametrize("path", SHARED_SKILLS + PROJECT_SKILLS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_description_opens_with_its_trigger(path):
    fields = frontmatter(path)
    if fields.get("disable-model-invocation") == "true":
        pytest.skip("a skill only a person invokes describes itself to people")

    description = fields["description"]
    if path in PROJECT_SKILLS:
        description = description.removeprefix("(project) ")

    assert re.match(r"Use (when|before|after) ", description), (
        f'{path.relative_to(REPO_ROOT)}: start the description with "Use when", "Use before", or "Use after" so agents know when to load the skill; '
        "a project skill may put (project) in front, and a skill with disable-model-invocation: true is exempt"
    )
