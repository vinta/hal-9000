---
name: audit-agent-settings
description: Use when auditing Claude Code or Codex settings or environment variables against current docs. Skip single-option lookups and direct edits that need no audit.
allowed-tools:
  - Bash(curl -sfL https://code.claude.com/*)
  - Bash(curl -sfL https://learn.chatgpt.com/*)
  - Bash(claude doctor)
  - Bash(strings:*)
  - Bash(codex --version)
  - Bash(codex --help)
  - Bash(codex doctor *)
  - Bash(codex features list)
  - Bash(timeout 120 codex exec --strict-config *)
  - Edit(~/.codex/config.toml)
  - Read(~/.claude/**)
  - Read(~/.codex/**)
---

# Audit agent settings

Use the platforms the user names. Otherwise offer the available targets, current platform first, with an option to audit both. Ask with `AskUserQuestion` in Claude Code or `request_user_input` in Codex when available, otherwise in plain text.

Read each selected platform's reference for its sources, configuration layers, probes and validation.

- [Codex](references/codex.md) covers profiles, project trust, managed policy and authentication.
- [Claude Code](references/claude-code.md) covers settings scopes, environment overrides and schema checks.

## Gather evidence

Run the commands under the reference's “Download and inventory” heading, replacing `<scratchpad>` with the session's scratchpad directory. Fetch fresh raw Markdown with `curl` on every audit. Use only those files for the documentation scan. WebFetch can pass long pages to another model in 100,000-character chunks. It once invented `rubyCrimsionPath` when asked to continue a list. Installed CLI checks establish behavior separately.

Verify the downloads and inventory every documented key and variable. If a page fails or its format changes, recover the missing entries from the official mirrors or identify the coverage gap in the report.

Inspect each available configuration layer and the client's launch environment. Track the source and effective value of every setting and variable, including overridden and ignored entries. For secrets, check only names and presence. If a dotfiles repo owns a file, inspect the repo copy, `git diff` and `git diff --cached` for that file.

Use the listed instructions, rules and memories to identify how the user works, including hooks, plugins, aliases, permissions, models, terminals and background jobs.

## Compare in both directions

- **Configured → documented.** Read the full entry for every configured key and variable. Flag changed defaults or semantics. For missing, deprecated, removed or ineffective settings, search all downloaded files and related official pages, then use the platform's probes. Verify installed behavior before proposing removal or migration. Propose migrating working legacy aliases. Mark inconclusive cases as unresolved.
- **Documented → unset.** Review every remaining entry once. Respect scope restrictions and skip admin-only suggestions unless the user manages that scope. Recommend a change only when a specific fact about this user's workflow supports it.

## Report and apply

Rank current problems by impact. Group suggestions under security, workflow and small ideas. Close with settings worth leaving alone because a change would disrupt the user's workflow. For each item, name the key or variable, explain its effect in one line and cite the user fact behind the recommendation.

For a report-only request, stop after the report. Otherwise honor prior choices and ask for any remaining picks grouped as above.

Before editing a tracked file with uncommitted changes, distinguish user edits from CLI writes. Honor explicit commit exclusions. Commit confirmed user edits separately first and leave automatic or uncertain changes uncommitted.

Apply only the selected changes at the intended scope. Read back the diff, run the platform's validator and report what took effect, what needs a restart or new session and what remains unverified.
