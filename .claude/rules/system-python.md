---
paths:
  - "bin/**"
  - "dotfiles/**/*.py"
  - "dotfiles/.claude/settings*.json"
  - "plugins/**/*.py"
  - "plugins/**/hooks.json"
  - "plugins/*/commands/*.md"
  - "skills/**/*.py"
  - "pyproject.toml"
  - "Makefile"
  - ".github/workflows/run-tests.yml"
---

# System Python Scripts

- **Python under `bin/`, `dotfiles/`, `plugins/`, and `skills/` must work on Python 3.9**: Those directories reach other people's machines, and there `python3` is whatever the OS ships. A stock macOS still ships 3.9.
- **Everywhere else follows the project floor, except what CI runs on 3.9**: `.agents/`, `.claude/`, `scripts/`, and `tests/` only ever run inside this checkout. Put a maintainer-only script there rather than in the four directories above, even when a hook or a skill starts it with a bare `python3`. `make test-system-python` runs `tests/` under 3.9, on Linux in CI and against Apple's own `python3` on a Mac, so `tests/` and any code a test loads or runs must still work on 3.9, and only that target catches a break there.
- **The shebang does not choose the interpreter for hook-run scripts**: The hooks in `settings.json` and in each plugin's `hooks.json`, and the statusline command, all name `python3` themselves, so only `bin/hal.py` is executed through its shebang, via the `bin/hal` symlink on `PATH`. Change a command string to change the interpreter; editing a shebang does nothing.
