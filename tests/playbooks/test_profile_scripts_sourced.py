from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
PROFILES = sorted(REPO_ROOT.glob("playbooks/roles/*/files/*_profile.sh"))
ZSH_GATE = 'ansible_facts["user_shell"] == "/bin/zsh"'


def role_tasks(profile):
    lines = [line for tasks in sorted(profile.parents[1].glob("tasks/*.yml")) for line in tasks.read_text(encoding="utf-8").splitlines()]
    bounds = [i for i, line in enumerate(lines) if line.startswith("- name:")] + [len(lines)]
    return ["\n".join(lines[start : bounds[n + 1]]) for n, start in enumerate(bounds[:-1])]


@pytest.mark.parametrize("profile", PROFILES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_profile_script_is_sourced_for_zsh(profile):
    sourced = any(profile.name in task and "lineinfile" in task and ZSH_GATE in task for task in role_tasks(profile))

    assert sourced, (
        f"{profile.relative_to(REPO_ROOT)} is never sourced: add a lineinfile task appending `source <path>` to ~/.zshrc, "
        f"gated on when: {ZSH_GATE} (the login shell, so a bash subprocess doesn't skip it)"
    )
