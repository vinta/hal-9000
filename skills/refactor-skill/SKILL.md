---
name: refactor-skill
description: Use when about to refactor or refine an existing skill, its SKILL.md or sibling files, from a full restructure down to a one-line wording fix; a change that looks too small to need this skill is not an exemption. Not for creating a skill from scratch
argument-hint: "[skill name | path/to/SKILL.md]"
allowed-tools:
  - WebFetch(domain:platform.claude.com)
  - WebFetch(domain:code.claude.com)
  - WebFetch(domain:developers.openai.com)
  - Edit(**/skills/**)
---

# Overview

Refactor a skill. Conditional material moves behind a pointer; unnecessary material leaves the skill.

## Instructions

Use `AskUserQuestion` in Claude Code or `request_user_input` in Codex when available.

1. **Pick the target.** If the invocation names one, resolve it to its `SKILL.md`. Otherwise ask which skill. For a full audit, read `SKILL.md` and every sibling file in its directory. For a targeted change, read `SKILL.md`, affected files, and references needed to assess their interactions. That change sets the scope: the verdicts below cover the lines it adds or touches, the rest of the skill stays as it is, and anything noticed there is a follow-up.

2. **Fetch the guides.** The platform and model guides below calibrate the delete, demote, and rewrite verdicts. Read each page's full text, not a fetch tool's summary of it: a summary misquotes long pages and misses parts of them.
   - For Claude, use the target skill's `model:` frontmatter, defaulting to `fable` when unset or `inherit`. For GPT, target `gpt-6.3-astra`. Follow the matching reference:
     - **A Claude model**: [references/claude-code.md](references/claude-code.md).
     - **A GPT model**: [references/codex.md](references/codex.md).

3. **Audit.** Give exactly one verdict to everything in scope: each frontmatter key, each body instruction, each sibling file, and each instruction inside a sibling file the model reads. Judge each against its bar below. Done when nothing in scope lacks a verdict.
   - **contradiction**: conflicts with another instruction, or the frontmatter promises what the body does not deliver, such as a `context: fork` skill whose body assumes conversation history. Record both sides.
   - **delete**: fails the no-op test, meaning the model the skill targets would behave the same without it, or the fetched pages say to remove it because it was written for an earlier model's habits. Judge defaults against those pages, not memory. Covers explanations of what the model already knows, emphasis that carries no instruction, sibling files neither `SKILL.md` nor the harness reaches, an example of a case the line's other examples already show, and text restating what a script the skill runs or a file it reads already says, except when to run the script and how to act on its output.
   - **demote**: real content that only some runs of the skill reach, or a check a script can decide, even when every run reaches it. Destinations: a file under `references/` linked from `SKILL.md`, one level deep; a script under `scripts/` when the steps are deterministic; a separate skill only when it needs its own trigger or another skill must reach it. Name the destination.
   - **rewrite**: right meaning, phrasing falls short of the fetched pages: a description that names features instead of triggers, a step with no completion criterion, a prohibition with no positive target, a rule shouted in capitals instead of explained. Also a rewrite when the line carries words that fail the no-op test on their own: a duplicate of another line, a definition of a term the model knows, or emphasis; a rationale, or the only example of a case, stays, since both steer the model. Among wordings that pass the bar, the shortest wins. Voice follows the system prompt: the body addresses the model as "you" and names the human as "the user", so "I" or "my" for the human, and "Claude" or "the agent" for the model, are rewrites; words quoted as user speech keep their own voice.
   - **keep**: earns its cost as written, and no shorter wording has the same effect.

   The bar per part:
   - **Frontmatter** (each key a decision, judged before the body): `disable-model-invocation: true` when only the user ever names the skill; omitted when the agent must reach the skill on its own, or another skill or a `CLAUDE.md` line invokes it. `user-invocable: false` when the human never runs it by hand. `context: fork` when the arguments fully specify the work and the body needs no conversation history. `model` and `effort` only when a run at the inherited value failed on the model the skill now runs on, since a level tuned on an earlier model does not carry over, and `model` only on a `context: fork` skill or one that owns the whole turn. `argument-hint` present when the skill takes arguments, absent when it does not.
   - **Description** (loaded into every session): every word does triggering work. Leads with when to use, names each distinct trigger once, marks the near miss it must not fire on. A user-invoked skill gets a one-line human-facing summary with no trigger list.
   - **Body** (in context from invocation to session end): actions, constraints, completion criteria, or reference every path through the skill needs. Require a fixed order only where correctness depends on it; route conditional workflows to supporting files. Written as standing instructions, since the body is never re-read.
   - **Sibling files** (loaded only when reached): each has a pointer in `SKILL.md` stating what it is and when to read it, or for a script, when to run it. A file with no pointer is unreachable, unless the harness reads it itself, as Codex reads `agents/openai.yaml`. Inside a file the model reads, each instruction meets the body's bar for the runs that reach the file: the pointer shows the file is reachable, not that every line in it is needed.

4. **Get decisions.** Reuse changes and verdicts the user already authorized. Resolve contradictions from instruction priority and explicit user intent where possible; for each unresolved one, ask with `AskUserQuestion` or `request_user_input`, each conflicting version an option. Present any remaining delete and demote proposals and collect sign-off; rewrites need none unless the user asked to review them first. Leave unapproved proposals untouched.

5. **Rewrite.** Apply the authorized changes, the resolved contradictions, the rewrites, and the signed-off deletes and demotes in one pass, without asking again. Apply only those: anything else noticed while editing is a follow-up to report in the final message. Keep the directory name and the `name` field, since renaming changes the slash command. Done when every audited item landed where its verdict says: kept, rewritten, demoted, or deleted. When the description changed, name a trigger test in the final message: `claude plugin eval` with a `tool_used: Skill` grader in Claude Code, or the `skill-creator` skill's forward-testing in Codex.
