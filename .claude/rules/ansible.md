---
paths:
  - "playbooks/**"
  - ".github/workflows/bootstrap-macos.yml"
---

# Ansible Playbooks

- **Re-runs must succeed**: `hal update` re-runs the whole playbook regularly and CI fails on any failed task, so every task must be safe to repeat. House style is an honest `changed_when:` that parses the tool's own already-up-to-date output (often on stderr, not stdout) so `hal update` output shows what actually changed, but a task reporting changed on every run is acceptable — there is no `changed=0` gate.
- **Install/upgrade pairs skip the double-run**: `register:` the install task and gate the upgrade task with `when: not <install>.changed`, so a fresh install isn't immediately "upgraded" again.
- **Deliberate deviations from upstream Ansible guidance — do not "fix" them**: `state: latest` for homebrew packages and `curl | sh` vendor install scripts are codified choices; `.ansible-lint` `skip_list` is the authority.
- Every install task carries a comment with its upstream doc/repo URL directly above it; keep them current (the `upgrade-playbooks` skill repoints them).
- **Adding a tool means updating CI too**: add the binary's `--version` call to the smoke-test step in `.github/workflows/bootstrap-macos.yml`.
- **Never run the playbook for real** — it installs software on this machine; CI runs the full bootstrap.
  - A dry-run via `cd playbooks && ansible-playbook site.yml --check --tags <role>` is fine.
