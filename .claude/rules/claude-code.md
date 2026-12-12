---
paths:
  - ".claude/**"
  - ".claude-plugin/**"
  - "**/CLAUDE.md"
  - "dotfiles/.claude/**"
  - "plugins/**"
  - "skills/**"
---

# Claude Code

- **Rules record decisions, not documentation**: When writing a rule file or CLAUDE.md entry, each line states a preference or contract; describe an external tool's behavior only as the reason for one, never as the whole line (that rots when the tool changes, and find-docs covers it), and quote no vendor string or version-specific identifier. Where a checked-in file already encodes the decision, cite it as the authority instead of restating its content.
- **A list item's lead-in ends with a colon outside it, and the text after starts with a capital**: Write `**Label**: Text` whether the lead-in is bold, a code span or a link, and put a gloss in parentheses before the colon, as in `**Label** (gloss): Text`. A dash, or a period or colon inside the bold, reads as a different kind of list, so every item in a list takes this one form.

## Sources

- Claude Code moves fast and its docs change under you. Before modifying anything Claude Code related (settings, rules, skills, plugins, marketplaces), and before answering a question about Claude Code, the Agent SDK, or the Claude API, consult the `claude-code-guide` agent: it reads the live docs, and `find-docs` (Context7) lags weekly releases. A page named by a skill, a rule, a memory, or the user is a primary source: fetch it directly. A URL recalled from training data is not.
- **Published claude.ai system prompts are a per-model-defaults signal only**: The per-model pages listed at https://platform.claude.com/docs/en/release-notes/system-prompts/overview show what Anthropic itself has to tell each model, so a behavior a page spells out is not that model's default. They apply to claude.ai, not to the API or Claude Code, so they never settle whether Claude Code's own prompt already carries a line.
- **Claude Code behavior archaeology**: For "when did prompt, flag, or env var X change", use https://github.com/marckrenn/claude-code-changelog, which extracts each release's system prompts, `tengu_*` feature flags, and CLI surface; its tag-to-tag compare shows when something appeared or died. Rejected as a pointer in `audit-agent-settings`: it tracks no settings keys, its env-var list is latest-release only while `strings` on the installed binary is version-matched ground truth, and its changelog text is the first-party file.

## Skills and plugins

- **Skill `model:` is turn-scoped, not skill-scoped**: An inline skill's `model:` override applies for the rest of the turn that invokes it, so composing such a skill mid-turn downgrades everything after it. Set `model:` only on `context: fork` skills or skills that always own the whole turn; `write-like-me`, `publish-plugins`, and `upgrade-playbooks` are the deliberate exceptions. For dispatcher skills, pass `model` per Agent call instead. Inside a `context: fork` skill the fork's own `model:` wins for every turn: an inline skill it invokes keeps its `model:` pin only on paper.
- **Skill `context: fork` caveats**: A fork gets no conversation history, so the body must open with an "invoking this skill IS the request" paragraph and take its input via args, quoting `$ARGUMENTS` on its own line rather than substituting it mid-sentence, where a sonnet fork read the substituted value as a placeholder name (`skills/pr/SKILL.md` is the authority). Backgrounded forks run the narrower background tool set (set `background: false` when a step needs a tool outside it), no skill fork gets `AskUserQuestion`, skill frontmatter hooks don't fire, and background-fork edits are outside `/rewind` checkpoints.
- **Shared skills name exact tools**: Everything under `skills/` also installs into other agents via `npx skills add`. Never strip a tool name to generic wording like "one single-select question": agents stopped following steps phrased that way.
- **Skill names are code in skill bodies**: A skill referenced by name reads `find-docs`, `best-practices`, `grilling`, never plain or capitalized.
- **hal-skills `tags` and `keywords` follow the `skills` order**: List each skill's terms as a group, in the order its skill appears in the marketplace entry's `skills`. `check_manifest_sync.py` enforces that order for `plugin.json` and the READMEs, but no file maps a tag to its skill, so keep tag order by hand.
- **Testing local skill or plugin changes**: Start the session with `claude --plugin-dir /usr/local/hal-9000/skills --plugin-dir /usr/local/hal-9000/plugins`; the checkout overrides the installed copies for that session, forks included. After each edit run `/reload-plugins`. No version bump, reinstall, marketplace swap, or restart. In the desktop app, where no flag reaches the session, invoke the `plugin-authoring` skill and symlink the plugin folder into the session mods folder it names; never disable the installed copy or set `CLAUDE_CODE_PLUGIN_DIRS` instead, since both rewrite `dotfiles/.claude/settings.json`. Never swap the `hal-9000` marketplace to the local directory instead: each `marketplace add` and reinstall rewrites `dotfiles/.claude/settings.json` through the symlink, and `plugin update` skips an unchanged version.

## Hooks

- **Hook matchers exclude `AskUserQuestion` from `PermissionRequest`**: `AskUserQuestion` fires `PreToolUse` and `PermissionRequest` back to back, so a `PermissionRequest` hook that treats every tool alike double-fires on a question. Negative lookahead in the `matcher` (a JavaScript regex) is the fix; `plugins/hal-voice/hooks/hooks.json` is the authority.
- **Hook config is snapshotted at session start**: An edit to a plugin's `hooks.json`, including a hand-patched copy under `~/.claude/plugins/cache/`, changes nothing until `/reload-plugins` or a restart. Reload before trusting a hook test.
