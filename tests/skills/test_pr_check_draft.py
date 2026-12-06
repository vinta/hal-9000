import runpy
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "skills/pr/scripts/check_pr_draft.py"
problems = runpy.run_path(str(SCRIPT))["problems"]


@pytest.mark.parametrize(
    "draft",
    [
        "Check skill descriptions in CI\n\nThe sync script ran only when `publish-plugins` did.",
        "Drop stale manifest entry\n\nBody.\n\nFix [#12](https://github.com/acme/app/issues/12)\nFix ENG-123",
        "Fixing the login timeout\n\nFixed by raising the timeout in `auth.py`.",
        "x" * 71,
    ],
)
def test_valid_drafts_pass(draft):
    assert problems(draft) == []


@pytest.mark.parametrize(
    ("draft", "expected"),
    [
        ("x" * 72, "title is 72 chars"),
        ("fix: drop stale entry\n\nBody.", "type prefix (fix:)"),
        ("feat(hal)!: new flag\n\nBody.", "type prefix (feat(hal)!:)"),
        ("Update `plugin.json`\n\nBody.", "backticks"),
        ("Title: Drop stale entry\n\nBody.", "label or heading"),
        ("## Drop stale entry\n\nBody.", "label or heading"),
        ("Drop stale entry\nBody right away.", "line 2 must be blank"),
        ("Drop stale entry\n\nBody.\n\nFix #12", "must read"),
        ("Drop stale entry\n\nBody.\n\nFix ENG-1\nFix ENG-1", "more than once"),
        ("", "empty"),
    ],
)
def test_invalid_drafts_report_the_problem(draft, expected):
    assert any(expected in problem for problem in problems(draft))


def test_cli_exit_codes():
    good = subprocess.run([sys.executable, str(SCRIPT), "Drop stale entry\n\nBody."], capture_output=True, text=True, check=False)  # noqa: S603 subprocess-without-shell-equals-true
    bad = subprocess.run([sys.executable, str(SCRIPT), "fix: x"], capture_output=True, text=True, check=False)  # noqa: S603 subprocess-without-shell-equals-true

    assert good.returncode == 0
    assert bad.returncode == 1
    assert "type prefix" in bad.stdout
