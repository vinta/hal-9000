import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
TASK_FILES = sorted(REPO_ROOT.glob("playbooks/roles/*/tasks/*.yml"))
PIPED_INSTALLER = re.compile(r'curl[^\n]*\|\s*(ba|z)?sh\b|sh -c "\$\(curl')


def tasks(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    bounds = [i for i, line in enumerate(lines) if line.startswith("- name:")] + [len(lines)]
    for n, start in enumerate(bounds[:-1]):
        yield start + 1, "\n".join(lines[start : bounds[n + 1]])


@pytest.mark.parametrize("path", TASK_FILES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_vendor_installers_have_creates(path):
    missing = [f"{path.relative_to(REPO_ROOT)}:{line}" for line, task in tasks(path) if PIPED_INSTALLER.search(task) and "creates:" not in task]

    assert not missing, (
        f"{missing}: a task that pipes a vendor script into a shell needs `creates:` on the binary it installs, "
        "so hal update doesn't re-download and re-run it (oh-my-zsh's installer overwrites ~/.zshrc)"
    )
