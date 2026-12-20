# hal-skills

Agentic skills sharpened by daily use:

- [commit](commit/SKILL.md): Splits your changes into atomic conventional commits, hunk by hunk if needed
- [pr](pr/SKILL.md): Opens a PR, rewrites a PR, or waits for CI and merges it, in seconds on a cheap model
- [rethink](rethink/SKILL.md): Judges whether a PR or plan solves the right problem, the right way, and as simply as possible
- [difference](difference/SKILL.md): A shortcut to answer "what's the difference? pros and cons?" very quickly
- [blindspot](blindspot/SKILL.md): Turns unknown unknowns into known unknowns, then lets you pick where to explore
- [same-page](same-page/SKILL.md): Makes the agent restate your goals in its own words, so you catch a misread before work starts
- [fuck-over-engineering](fuck-over-engineering/SKILL.md): Ranks what to cut in your codebase, deletes only what you pick
- [best-practices](best-practices/SKILL.md): Searches the web for the recommended way and common gotchas
- [sync-local-repos](sync-local-repos/SKILL.md): Pulls every repo in your workspace, then rebases your branch onto the default branch
- [write-like-me](write-like-me/SKILL.md): Drafts or rewrites English prose in my own voice at native fluency
- [audit-agent-settings](audit-agent-settings/SKILL.md): Audits your Claude Code or Codex settings against the latest docs
- [enforce-agent-rules](enforce-agent-rules/SKILL.md): Turns the agent rules a machine can check into tests, lints, hooks, and scripts
- [refactor-agents-md](refactor-agents-md/SKILL.md): Refactors a CLAUDE.md or AGENTS.md so every line earns its always-loaded cost
- [refactor-memory](refactor-memory/SKILL.md): Prunes stale Claude Code and Codex memories, applies only what you pick
- [refactor-skill](refactor-skill/SKILL.md): Refactors a skill by simplifying it instead of complicating it

```bash
# Claude Code
claude plugin marketplace add vinta/hal-9000
claude plugin install hal-skills@hal-9000

# Codex
codex plugin marketplace add vinta/hal-9000
codex plugin add hal-skills@hal-9000
```

If you want to use them in other coding agents:

```bash
npx skills add vinta/hal-9000
```

## Privacy

These skills collect nothing. A few talk to other services when you run them:

- `pr` pushes your branch and opens, updates, or merges the PR on GitHub, via `git` and `gh`
- `rethink` reads the PR on GitHub via `gh`, and sends search queries to Context7 and web search (through the `best-practices` skill)
- `best-practices` sends search queries to Context7 (through the `find-docs` skill) and to web search
- `blindspot` sends search queries to Context7 (through the `find-docs` skill) and to web search
- `difference` sends search queries to web search
- `fuck-over-engineering` sends search queries to Context7 (through the `find-docs` skill, when installed)
- `write-like-me` reads READMEs and docs in your other repos, and your recent PRs and issues, to match your existing writing
- `refactor-agents-md` sends lines of your CLAUDE.md or AGENTS.md to Claude via `claude -p`, on your own account, when a Claude model reads the file, to check which lines the model already follows
- `audit-agent-settings`, `refactor-agents-md`, `refactor-memory`, and `refactor-skill` read public docs from Anthropic and OpenAI
- `sync-local-repos` pulls each repo from its `origin` and force-pushes your rebased branch only when you approve, via `git`
