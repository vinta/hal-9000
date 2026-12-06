import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_ci_ansible_lint_matches_uv_lock():
    workflow = (REPO_ROOT / ".github/workflows/validate-playbooks.yml").read_text(encoding="utf-8")
    pinned = re.search(r"uses: ansible/ansible-lint@[0-9a-f]{40} # v(\S+)", workflow)
    locked = re.search(r'^name = "ansible-lint"\nversion = "([^"]+)"', (REPO_ROOT / "uv.lock").read_text(encoding="utf-8"), re.MULTILINE)

    assert pinned, "validate-playbooks.yml must pin ansible/ansible-lint to a commit SHA with its tag in a trailing # vX.Y.Z comment"
    assert locked, "uv.lock has no ansible-lint package"
    assert pinned.group(1) == locked.group(1), (
        f"CI lints with ansible-lint {pinned.group(1)} but make lint uses {locked.group(1)} from uv.lock; "
        f"repin validate-playbooks.yml to `uses: ansible/ansible-lint@<sha> # v{locked.group(1)}`, "
        f"with <sha> from `gh api repos/ansible/ansible-lint/commits/v{locked.group(1)} --jq .sha`"
    )
