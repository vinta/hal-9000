# Codex

## Download and inventory

```bash
curl -sfL https://learn.chatgpt.com/llms.txt -o <scratchpad>/codex-llms.txt
curl -sfL https://learn.chatgpt.com/docs/config-file/config-basic.md -o <scratchpad>/codex-config-basic.md
curl -sfL https://learn.chatgpt.com/docs/config-file/config-advanced.md -o <scratchpad>/codex-config-advanced.md
curl -sfL https://learn.chatgpt.com/docs/config-file/config-reference.md -o <scratchpad>/codex-config-reference.md
curl -sfL https://learn.chatgpt.com/docs/config-file/environment-variables.md -o <scratchpad>/codex-environment-variables.md

rg -n '^## |^[[:space:]]+key:' <scratchpad>/codex-config-reference.md
rg -n '^## |^\|[[:space:]]*`[A-Z][A-Z0-9_]*`' <scratchpad>/codex-environment-variables.md
```

Keep the `config.toml` and `requirements.toml` inventories separate. Check for one `key:` per `ConfigTable` object. Keys can use either quote style and repeat within or across sections. Read every matching object through its closing `},` and follow its explanatory links. Match placeholders such as `model_providers.<id>.env_key` to actual table names. Include the user-defined variable names those entries reference alongside the public environment table rows.

Use `codex-llms.txt` to find raw Markdown for follow-ups. Fetch the linked pages below when the corresponding check applies.

## Resolve the effective configuration

Identify the client, execution host, working directory, selected profile and launch overrides. Resolve `$CODEX_HOME` (default `~/.codex`). Inspect the available layers in [configuration precedence](https://learn.chatgpt.com/docs/config-file/config-basic.md#configuration-precedence). Use [Advanced configuration](https://learn.chatgpt.com/docs/config-file/config-advanced.md) to check profile files, project trust, project restrictions and relative paths. Distinguish a setting ignored in one scope from an unsupported key.

- **Profiles** — Check `$CODEX_HOME/<name>.config.toml`. A legacy `[profiles.<name>]` table can block `--profile` even when the new file exists. Verify with the installed CLI. For an approved migration, reconcile settings as top-level keys in the profile file before removing the legacy table and selector.
- **Managed environments** — Read [Managed configuration](https://learn.chatgpt.com/docs/enterprise/managed-configuration.md), especially “Managed defaults” and “Locations and precedence”. Separate ordinary cloud defaults, legacy device overrides and enforced requirements. Check the relevant execution environment and each field's merge rules against the `requirements.toml` reference. A local file alone cannot establish cloud or MDM enforcement.
- **Workflow** — Follow [instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md) for user and project files, overrides and fallback names. Read configured instruction files, [rules](https://learn.chatgpt.com/docs/agent-configuration/rules.md) and hooks beside active layers. Check [local memory storage](https://learn.chatgpt.com/docs/customization/memories.md#local-memory-storage) for the applicable `memories/` or `memories_v2/` stores. Use relevant summaries and entries as read-only context.
- **Authentication** — Check the command's environment alongside stored login status. For unexpected auth, read [API key auth](https://learn.chatgpt.com/docs/non-interactive-mode.md#use-api-key-auth) and [access tokens](https://learn.chatgpt.com/docs/enterprise/access-tokens.md). In an isolated test, `CODEX_API_KEY` silently overrode a saved key for `codex exec`, while `OPENAI_API_KEY` alone did not. Check `CODEX_ACCESS_TOKEN` separately. Doctor and login status alone cannot identify the credential a command will use.

## Verify installed behavior

Record `codex --version` and check `codex --help` and `codex doctor --help` before probing. Run diagnostics in the audited project and environment.

- Read the config and ignored-key details in `codex doctor --all`. Separate config failures from unrelated auth, connectivity and runtime diagnostics. Review output before sharing, even with the redacted `--json` report. See [doctor](https://learn.chatgpt.com/docs/developer-commands.md#codex-doctor).
- For flags, read both stage and value in `codex features list`. A removed flag such as `responses_websockets` can still display `true`. Distinguish removed flags from deprecated ones such as `web_search_cached` and `web_search_request`. Check each command's help before attributing its output to a selected profile. Without `--profile` support, doctor and features cannot verify that profile.
- For disputed keys, inspect the property and referenced definitions after `curl -sfL https://learn.chatgpt.com/docs/config-schema.json -o <scratchpad>/codex-config-schema.json`. The schema can still list obsolete fields such as `profiles`. Resolve `command -v codex` through symlinks or launchers before checking `strings -a /path/to/real/codex`. Look for nearby diagnostics. A string may belong to a migration or warning, and a missing string alone proves nothing.
- Corroborate with a controlled load. For example, doctor can report `experimental_instructions_file` as ignored while a missing `model_instructions_file` stops loading. Use a separate, pre-created `CODEX_HOME`, a disposable working directory and fake credentials for experiments that can write state, including MCP, feature, plugin and login changes.

## Validate changes

Parse each edited TOML file with Python 3.11+ and rerun doctor. A successful parse or startup can still hide ignored keys.

```bash
python3 -c 'import sys, tomllib; tomllib.load(open(sys.argv[1], "rb"))' /path/to/config.toml
```

For strict validation, check `codex exec --help` and include the audited `--profile <name>` and `-C <dir>` when applicable. Skip this command for read-only audits. A valid configuration starts a live session that can run hooks and MCP servers.

```bash
timeout 120 codex exec --strict-config --skip-git-repo-check 'Reply OK' </dev/null
```

An unknown field can stop loading at the first error. Recheck after corrections. Report strict validation as unverified if skipped, timed out or interrupted during startup. Passing `--strict-config` to the TUI, doctor or features is no substitute for this check.

Verify changes in a fresh invocation with the same environment, profile and project trust. Rules load at startup and feature changes affect future sessions. Follow key-specific activation instructions and restart the affected client for startup settings. Check existing threads and shared daemons separately before claiming a reload.

## Interpret the user's setup

- **Drift** — Trust decisions, plugin enablement and MCP commands can rewrite user config. In an isolated test, `codex mcp add` expanded an inline table and dropped its trailing comment. Check authorship before committing a diff.
- **Leave alone** — If commands rely on login-shell initialization, preserve it. Check `allow_login_shell` for both explicit `login = true` and omitted `login` before suggesting `false`.
