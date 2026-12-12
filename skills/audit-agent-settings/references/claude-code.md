# Claude Code

## Download and inventory

```bash
curl -sfL https://code.claude.com/docs/en/settings.md -o <scratchpad>/cc-docs-settings.md
curl -sfL https://code.claude.com/docs/en/settings-reference.md -o <scratchpad>/cc-docs-settings-reference.md
curl -sfL https://code.claude.com/docs/en/env-vars.md -o <scratchpad>/cc-docs-env-vars.md

rg -n '^### `' <scratchpad>/cc-docs-settings-reference.md
sed -n '/^## Variables$/,/^## /p' <scratchpad>/cc-docs-env-vars.md | rg '^\| `'
```

Read `settings.md` in full for scope and precedence. Match each “Settings index” row to its complete level-three section in `settings-reference.md`. In `env-vars.md`, each row under “Variables” is a complete entry. Later tables include examples of subprocess variables. Find related pages on permissions, hooks and sandboxing in [the docs index](https://code.claude.com/docs/llms.txt) and fetch their `.md` mirrors.

## Resolve the effective configuration

Check `settings.json` under `CLAUDE_CONFIG_DIR` (default `~/.claude`), shared `.claude/settings.json`, local `.claude/settings.local.json`, launch overrides and available managed settings. For entries marked “Global config”, inspect only the documented settings in `~/.claude.json`. Check each environment variable's precedence against its paired setting.

Read the active user and project instructions (`CLAUDE.md` or `AGENTS.md`), applicable rules and auto memory for workflow context.

## Verify installed behavior

Look beyond the main settings page. For example, the skills page documented `skillOverrides` first. The editor schema at `https://json.schemastore.org/claude-code-settings.json` can lag releases.

Inspect the installed executable for disputed keys and variables. Replace the example name in both patterns, escaping regex characters in the second. The first search narrows the binary to matching lines.

```bash
rg -aF 'skipAutoPermissionPrompt' "$(command -v claude)" | rg -ao --no-unicode '[[:print:]]{0,200}skipAutoPermissionPrompt[[:print:]]{0,200}'
```

Check how the surrounding code uses each match. A migration once read `skipAutoPermissionPrompt` when a docs-only audit flagged it as dead. A past probe also found `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` silently forced manual permission mode despite `defaultMode: "auto"`. Confirm you inspected the executable and verify current behavior before treating a match or a miss as conclusive.

## Validate changes

Run `claude doctor` and read “Invalid settings”. It can exit 0 even when a schema error like `{"cleanupPeriodDays": "soon"}` makes Claude Code skip a valid JSON file. Check “When edits take effect” in `settings.md` for changes that require a new session.

## Leave-alone example

Before disabling telemetry, check “Features that need feature-flag fetching” in `env-vars.md` for features the user relies on and exceptions for the specific switch.
