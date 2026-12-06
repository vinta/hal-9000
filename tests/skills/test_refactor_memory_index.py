import runpy
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "skills/refactor-memory/scripts/check_index.py"
problems = runpy.run_path(str(SCRIPT))["problems"]


def topic(name, body=""):
    return f"---\nname: {name}\ndescription: x\nmetadata:\n  type: feedback\n---\n\n{body}\n"


@pytest.fixture
def memory(tmp_path):
    (tmp_path / "MEMORY.md").write_text("# Memory\n\n## Prefs\n\n- [A](feedback_a.md) — hook\n- [B](project_b.md) — hook\n", encoding="utf-8")
    (tmp_path / "feedback_a.md").write_text(topic("feedback-a", "See [[project-b]]."), encoding="utf-8")
    (tmp_path / "project_b.md").write_text(topic("project-b"), encoding="utf-8")
    return tmp_path


def test_consistent_directory_passes(memory):
    assert problems(memory) == []


def test_unindexed_file(memory):
    (memory / "user_c.md").write_text(topic("user-c"), encoding="utf-8")

    assert problems(memory) == ["user_c.md has no MEMORY.md entry"]


def test_entry_to_missing_file(memory):
    (memory / "project_b.md").unlink()

    assert "MEMORY.md links project_b.md, which does not exist" in problems(memory)


def test_duplicate_entry(memory):
    with (memory / "MEMORY.md").open("a", encoding="utf-8") as index:
        index.write("- [A again](feedback_a.md) — hook\n")

    assert problems(memory) == ["feedback_a.md has 2 MEMORY.md entries; keep one"]


@pytest.mark.parametrize(("link", "expected"), [("project_b.md", "a filename"), ("project-z", "no memory carries")])
def test_broken_links(memory, link, expected):
    (memory / "project_b.md").write_text(topic("project-b", f"Related: [[{link}]]."), encoding="utf-8")

    assert any(expected in problem for problem in problems(memory))


def test_cli_exit_codes(memory):
    good = subprocess.run([sys.executable, str(SCRIPT), str(memory)], capture_output=True, text=True, check=False)  # noqa: S603 subprocess-without-shell-equals-true
    (memory / "user_c.md").write_text(topic("user-c"), encoding="utf-8")
    bad = subprocess.run([sys.executable, str(SCRIPT), str(memory)], capture_output=True, text=True, check=False)  # noqa: S603 subprocess-without-shell-equals-true

    assert good.returncode == 0
    assert bad.returncode == 1
    assert "user_c.md has no MEMORY.md entry" in bad.stdout
