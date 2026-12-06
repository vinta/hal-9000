import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
GENERATED = Path("dotfiles/.hal_completion.zsh")


def without_checkout_path(text):
    # The generator bakes in the absolute path of the checkout it ran from
    return re.sub(r"\S+(?=/playbooks/site\.yml)", "<checkout>", text)


def test_committed_completion_matches_generator(tmp_path):
    # The generator writes next to its own repo root, so run a copy against a scratch tree
    for relative in ("bin/hal.py", "scripts/generate-zsh-completion.py", "dotfiles/hal_dotfiles.json"):
        (tmp_path / relative).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(REPO_ROOT / relative, tmp_path / relative)

    subprocess.run([sys.executable, str(tmp_path / "scripts/generate-zsh-completion.py")], check=True, capture_output=True)  # noqa: S603 subprocess-without-shell-equals-true

    expected = without_checkout_path((tmp_path / GENERATED).read_text(encoding="utf-8"))
    committed = without_checkout_path((REPO_ROOT / GENERATED).read_text(encoding="utf-8"))
    assert committed == expected, f"{GENERATED} is stale or hand-edited; run make hal-completion"
