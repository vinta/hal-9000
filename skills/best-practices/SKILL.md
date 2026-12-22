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

When the recommendation depends on a fact only the user can confirm, such as whether an environment is running today, ask before researching, with `AskUserQuestion` in Claude Code or `request_user_input` in Codex when available. A repository record shows only what was true when it was written. Otherwise start without asking.

Dedicate a query to pitfalls, such as "common mistakes with X" or "X gotchas in production". Issue threads, migration guides and postmortems often cover failures that introductory docs miss.

- **Narrow**: If one tool's docs or issue tracker can settle the whole request, research it yourself. Run independent lookups in parallel.
- **Broad**: For design choices, alternatives or setups spanning tools, split the work into 2–4 distinct queries. A CI design question stays broad even if it includes a single CLI check. Alongside the pitfalls query, dedicate one to how leading open source projects or production teams solve the problem. Their practice can differ from official guidance.

## Run the research

For broad research, start one subagent per query in parallel within the session's limits. In Claude Code, pass `model: sonnet` on each `Agent` call. In Codex, use `spawn_agent` and prefer a faster model when permitted and available. Otherwise inherit the model. Research any remaining queries yourself.

If a check may require a sandbox, look for the command in your instructions or consult an available sandbox skill. Open each brief with the user's situation, constraints, the assigned question and what others cover. Include the exact sandbox command and conditions or say when none is available.

Write these rules into each brief in your own words, fitted to its question. Follow the first three for direct research too, where the sandbox applies only to tools, packages or scripts that aren't installed.

- Use `find-docs` and web search (`WebSearch` in Claude Code, `web_search` in Codex), and run `find-docs`' `ctx7` commands as written: these documentation lookups are separate from running the tool under research.
- Read the page behind each claim and flag any that wouldn't open. X/Twitter posts don't open directly: fetch `https://api.fxtwitter.com/2/thread/<post id>` from the [FxTwitter API](https://docs.fxembed.com/api/twitter/) instead. Find posts with a web search limited to the `x.com` domain (`allowed_domains` on `WebSearch` in Claude Code), since a `site:x.com` query returns none and the API's `/2/search` can be unavailable.
- Check the tool's docs and source first. Run it only when verification requires execution, and only in the specified sandbox. Without that sandbox, skip execution and report the gap.
- Keep searching while results add useful findings. Stop once each part of the question has a good source and new results repeat what you have.
- Return the recommended approach, concrete code or configuration examples and every pitfall, including minor or uncertain ones, one line each with its consequence. You rank and filter them.
- Cite each claim's source and give its publication date when available.

## Verify and act

Test claims that determine the recommendation when a short check with the project's installed tools can settle them. Report what each check showed. If a requested run was blocked, distinguish source evidence from observed results and give the sandbox command if known.

Explain the recommended approach and key patterns for this setup. Include pitfalls and their consequences for each recommendation. Keep each claim's citation and any uncertainty, single-source or unread-page caveat. When sources disagree, identify both positions and what settles the question here, or say what remains open.

Carry out and verify any implementation the user requested.
