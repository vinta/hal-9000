---
name: best-practices
description: Use when about to choose, configure, or refine a tool, library, config format, API pattern, or project setup, or before proposing a design or fix of your own — research current guidance, pitfalls, and prior art for the problem it solves first; already knowing an approach, or assuming no prior art exists, is not an exemption. Also use when the user asks about best practices, gotchas, or recommended patterns, or asks to search online before a recommendation or choice, since a bare web search skips the pitfalls and prior-art queries; not for plain fact lookups
argument-hint: "[problem, tool, library, or pattern to research]"
allowed-tools:
  - WebSearch
  - WebFetch
  - Bash(ctx7:*)
  - Bash(npx ctx7:*)
  - Bash(npx ctx7@latest:*)
---

# Research best practices

Research the underlying problem using current sources, even if you already know a solution. Collect the findings from each query before recommending or implementing anything. Requests like "refine X" or "set up Y" tell you what to do after research.

## Scope the research

Check the project's dependencies, versions, helpers and configuration. Include relevant constraints and existing solutions in every query and brief. Keep private details out of external searches.

Dedicate a query to pitfalls, such as "common mistakes with X" or "X gotchas in production". Issue threads, migration guides and postmortems often cover failures that introductory docs miss.

- **Narrow** — If one tool's docs or issue tracker can settle the whole request, research it yourself. Run independent lookups in parallel.
- **Broad** — For design choices, alternatives or setups spanning tools, split the work into 2–4 distinct queries. A CI design question stays broad even if it includes a single CLI check. Alongside the pitfalls query, dedicate one to how leading open source projects or production teams solve the problem. Their practice can differ from official guidance.

## Run the research

For broad research, start one subagent per query in parallel within the session's limits. In Claude Code, pass `model: sonnet` on each `Agent` call. In Codex, use `spawn_agent` and prefer a faster model when permitted and available. Otherwise inherit the model. Research any remaining queries yourself.

If a check may require a sandbox, look for the command in your instructions or consult an available sandbox skill. Open each brief with the user's situation, constraints, the assigned question and what others cover. Include the exact sandbox command and conditions or say when none is available.

Follow these rules for direct research too. End each brief with the block verbatim, since paraphrasing can cause researchers to skip the `ctx7` lookups.

> Use `find-docs` and web search (`WebSearch` in Claude Code, `web_search` in Codex). Run `find-docs`' `ctx7` commands as written. These documentation lookups are separate from running the tool under research. Read the page behind each claim and flag any you couldn't open.
>
> Check the tool's docs and source first. Run it only when verification requires execution. As a subagent, use only the specified sandbox. The same restriction applies to direct research on uninstalled tools, packages or scripts. If the required sandbox is unavailable, skip execution and report the gap.
>
> As a subagent, stop after about 15 tool calls or sooner if results repeat. Return the recommended approach, concrete code or configuration examples and every pitfall, including minor or uncertain ones. Give each pitfall one line with its consequence. The caller ranks and filters them. Cite each claim's source and give its publication date when available.

## Verify and act

Test claims that determine the recommendation when a short check with the project's installed tools can settle them. Report what each check showed. If a requested run was blocked, distinguish source evidence from observed results and give the sandbox command if known.

Explain the recommended approach and key patterns for this setup. Include pitfalls and their consequences for each recommendation. Keep each claim's citation and any uncertainty, single-source or unread-page caveat. When sources disagree, identify both positions and what settles the question here, or say what remains open.

Carry out and verify any implementation the user requested.
