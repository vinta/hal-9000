import re
from pathlib import Path

import pytest

README = Path(__file__).resolve().parents[2] / "README.md"
SKILL_LINES = re.findall(r"^- \[([^\]]+)\]\(skills/[^)]+/SKILL\.md\): (.+)$", README.read_text(encoding="utf-8"), re.MULTILINE)

# GitHub's repo page fits about 800px of proportional text per line, so this cap is approximate.
MAX_CHARS = 105


@pytest.mark.parametrize(("name", "description"), SKILL_LINES, ids=[name for name, _ in SKILL_LINES])
def test_skill_line_fits_one_line_on_github(name, description):
    length = len(f"{name}: {description}")

    assert length <= MAX_CHARS, (
        f"README.md: the {name} line shows {length} characters and wraps on GitHub's repo page; "
        f"shorten its description by {length - MAX_CHARS} or more, in skills/README.md and skills/{name}/agents/openai.yaml too"
    )
