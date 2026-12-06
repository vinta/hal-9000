import runpy
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "skills/commit/scripts/check_message.py"
problems = runpy.run_path(str(SCRIPT))["problems"]
FOOTER = "Co-Authored-By: Claude <noreply@anthropic.com>"


@pytest.mark.parametrize(
    "message",
    [
        f"fix: drop stale manifest entry\n\nThe manifest listed a deleted skill.\n\n{FOOTER}",
        f"docs: tighten Codex instructions\n\n{FOOTER}",
        "build: bump ruff to 0.17.4",
        "chore: disable unused plugin",
        "ci: pin the macOS runner",
        "perf: cache the lookup",
        "revert: use rsync for backups",
        "refactor: " + "x" * 62,
    ],
)
def test_valid_messages_pass(message):
    assert problems(message) == []


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("config: raise the timeout", "subject must start with"),
        ("fix(hal): handle missing config", "subject must start with"),
        ("Fix the thing", "subject must start with"),
        ("refactor: " + "x" * 63, "subject is 73 chars"),
        ("fix: x\n\nFirst line of a reflowed body,\nsecond line of it.", "more than one line"),
        (f"fix: x\n\n{FOOTER}\n\nTrailing text.", "on the last line"),
        ("fix: x\n\nCo-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>", "is not one of"),
        ("", "empty"),
    ],
)
def test_invalid_messages_report_the_problem(message, expected):
    assert any(expected in problem for problem in problems(message))


def test_cli_exit_codes():
    good = subprocess.run([sys.executable, str(SCRIPT), "fix: x"], capture_output=True, text=True, check=False)  # noqa: S603 subprocess-without-shell-equals-true
    bad = subprocess.run([sys.executable, str(SCRIPT), "config: x"], capture_output=True, text=True, check=False)  # noqa: S603 subprocess-without-shell-equals-true

    assert (good.returncode, good.stdout) == (0, "\n")
    assert bad.returncode == 1
    assert "subject must start with" in bad.stdout
