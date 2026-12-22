---
name: publish-plugins
description: (project) Use when editing any file under skills/ or plugins/ to bump the plugin version and check the manifests
user-invocable: true
model: sonnet
effort: medium
metadata:
  internal: true
---

# Publish Plugins

Each plugin owns its version in its own `.claude-plugin/plugin.json`, and no plugin entry in the repo-root `.claude-plugin/marketplace.json` carries a `version`.

## Find the changed plugins

```bash
git diff --name-only --merge-base origin/main
```

`skills/**` belongs to `hal-skills`, `plugins/<name>/**` to that plugin. A directory under `plugins/` with no `.claude-plugin/plugin.json` is not a plugin and has no version to bump. Only the plugins with changes are candidates for a bump.

## Check what is already bumped

For each candidate, compare the working-tree version against `origin/main`:

```bash
git show origin/main:skills/.claude-plugin/plugin.json
```

If a plugin's version already differs from `origin/main`, it was bumped for unreleased work. **Do not bump it again.** Only bump a plugin whose version still matches `origin/main`. Check each candidate independently — a change under `skills/` says nothing about whether `hal-voice` needs a bump.

## Bump

- **Patch** (0.2.0 -> 0.2.1): Bug fixes, config changes, style cleanup.
- **Minor** (0.2.0 -> 0.3.0): New features, new hooks, new commands.
- **Major** (0.2.0 -> 1.0.0): Breaking changes to hook behavior or config format.

When a change makes a plugin rely on a Claude Code feature it did not use before (a mod's `$` API, hook or prop, a hook event, or a manifest or frontmatter field), find the Claude Code release that added it in the [changelog](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md). Set the floor (`">=X.Y.Z"`) to that release when it is newer than both the plugin's current `engines["claude-code"]` floor, if any, and the release that added `engines` itself, so older clients keep the previous plugin release instead of loading one that breaks. A floor at or below the `engines` release adds nothing: Claude Code 2.0.15 through 2.1.75 reject any manifest that has the field, and later clients before that release ignore it.

## Check the manifests are in sync

```bash
python3 .agents/skills/publish-plugins/scripts/check_manifest_sync.py
```

Fix the files it names, then run it again.

## Check the skill descriptions are in sync

```bash
python3 .agents/skills/publish-plugins/scripts/check_skill_descriptions_sync.py
```

Treat the README descriptions as the source of truth. Keep descriptions as single-line double-quoted strings. Fix missing entries or mismatches, then rerun until the check passes.

## Validate

```bash
make lint-claude-code-mods
```

`--strict` fails on warnings too, such as a type error in a mod's TypeScript hooks module or its tests.

## Run the mod tests

```bash
make test-claude-code-mods
```

Fix the failing test or the module, then rerun until every test passes; a command that fails to start is not a pass.

## Check the skills still group for other agents

```bash
npx -y skills@latest add . -l
```

This lists what `npx skills add vinta/hal-9000` will offer, reading the working tree instead of the published repo, and installs nothing. When a permission rule denies the command, ask the user to run it, with the `!` prefix in Claude Code, and check the output they get. Every skill has to appear under the `Hal Skills` heading with a count matching the `skills` list. A skill listed without that heading means the `hal-skills` marketplace entry lost its `name` or its `skills` array — that CLI reads only the two manifests at the repo root, so it never sees `skills/.claude-plugin/plugin.json`.

## Commit the bump

Once every check above passes, commit a bump made on its own through the `commit` skill with no argument: its subject already says why a bump exists.
