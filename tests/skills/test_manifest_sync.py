import runpy
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / ".agents/skills/publish-plugins/scripts/check_manifest_sync.py"


def test_marketplace_entries_match_plugin_manifests(capsys):
    main = runpy.run_path(str(SCRIPT))["main"]

    assert main() == 0, capsys.readouterr().out
