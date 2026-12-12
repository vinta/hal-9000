---
name: refactor-skill
description: Use when auditing or editing an existing skill's SKILL.md or supporting files, even for a one-line fix or layout change. Skip requests to create a skill or simply read or run one.
argument-hint: "[skill name | path/to/SKILL.md]"
allowed-tools:
  - WebFetch(domain:platform.claude.com)
  - WebFetch(domain:code.claude.com)
  - WebFetch(domain:developers.openai.com)
  - Edit(**/skills/**)
---

# Refactor a skill

Judge each instruction against every model that uses the skill. Keep shared instructions in `SKILL.md` and link to conditional guidance where readers need it.

Use `AskUserQuestion` in Claude Code or `request_user_input` in Codex when available.

## Identify the skill and its readers

Identify the skill and its readers from the request and context. Ask only about remaining ambiguity. Resolve the skill name or path to its `SKILL.md`.

Read both references for a shared skill. Otherwise read only the relevant one.

- [Claude Code](references/claude-code.md) covers platform and model guides. Use the target skill's `model` field, defaulting to `fable` when absent or set to `inherit`.
- [Codex](references/codex.md) covers skill and prompting guidance for `gpt-6.3-astra`.

For a full audit, read every file in the skill directory. For a targeted edit, read `SKILL.md`, the affected files and any references needed to understand their interactions, but audit and change only lines the request adds or touches. Report unrelated findings as follow-ups.

## Fetch the guides

Even for a one-line edit, read the full text of each guide the references require for this task. Where a reference names sections, read those sections in full. Summaries can omit or misquote instructions. Reuse current pages already read in this conversation. Proceed once you've read every applicable guide for each reader or told the user which pages failed to load.

## Audit

- **Frontmatter**: Judge each key before the body. Check how users, other skills and instruction files invoke the skill.
  - Set `disable-model-invocation: true` for manual-only skills. Omit it if the model should select the skill or if another skill, `CLAUDE.md` or `AGENTS.md` calls it.
  - Set `user-invocable: false` when the user never runs the skill by hand.
  - Include `argument-hint` when the skill takes arguments. Otherwise omit it.
  - Use `context: fork` when the arguments fully specify the work and it needs no conversation history.
  - Pin `model` or `effort` only after the inherited setting failed on the current model. Earlier tuning may no longer apply. Pin `model` only for a fork or a skill that owns the whole turn.
- **Description**: Lead with when to use the skill. Name each trigger once and distinguish the closest request that should skip it. For manual-only skills, write a one-line summary for the user.
- **Body**: Keep actions, constraints, completion criteria and pointers every run needs. Require a fixed order only where correctness depends on it. Write standing instructions because the body stays in context without being reread.
- **Supporting files**: Check that `SKILL.md` says what each file provides and when to read or run it. Exempt files the platform reads directly, such as Codex's `agents/openai.yaml`, from the link requirement. Apply the body's criteria to instructions in each file for the runs that reach it.

Give every item in scope exactly one verdict. Cover each frontmatter key, body instruction and supporting file, plus each instruction inside files the model reads.

- **Contradiction**: Two instructions cannot both hold, or the body breaks a frontmatter promise, as when a fork relies on conversation history. Record both sides.
- **Delete**: Removing it changes nothing for any reader, or a guide recommends retiring an older model's workaround and no reader still needs it. Check defaults against the guides. Look for familiar explanations, empty emphasis, repeated examples of the same case, unreachable files and text duplicating a script or file the skill uses. Preserve when to run a script and how to act on its output.
- **Demote**: Link conditional guidance directly from `SKILL.md` to a file under `references/`. Move deterministic checks to `scripts/`, even if every run needs them. Propose a separate skill only when the workflow needs its own trigger or another skill must invoke it.
- **Rewrite**: Preserve the meaning while meeting the guides. Replace feature lists with triggers, give steps completion criteria and explain the desired behavior behind prohibitions or emphatic rules. Trim repetition, familiar definitions and empty emphasis. Retain reasons and the only example of each distinct case, since both steer behavior. Prefer wording a guide tested for this instruction if all readers allow it. Otherwise use the shortest equivalent. Address the model as "you" and refer to the human as "the user", preserving the speaker's voice in quotes.
- **Keep**: At least one reader needs it, it works for the others and no shorter wording works as well.

## Get decisions and apply changes

Honor prior approvals. Resolve conflicts by instruction priority and explicit user intent. For each unresolved conflict, offer the competing versions as choices. Get approval for remaining deletions and demotions, showing each proposed destination. Rewrites need approval only if the user requested review.

Check references before removing or moving guidance. Apply the requested changes, resolved conflicts, rewrites and approved deletions or demotions together. Update affected pointers. Keep the directory name and `name` field to preserve the slash command. Verify the diff against each verdict and leave unapproved proposals untouched.

When a change addresses a mistake in this session, check the rest of the session's work for the same mistake. Fix or report each recurrence before replying.

If the description changed, name a trigger test in the final message. Use `claude plugin eval` with a `tool_used: Skill` grader in Claude Code or the `skill-creator` skill's forward-testing in Codex.

## Rewrite whole files on request

When the user asks to rewrite the whole skill, or to shorten or condense it, apply the changes as a whole-file rewrite, since verdicts leave structure and wording in place.

1. **Baseline**: When the skill has eval cases, run them on the unedited skill, at least three runs per case, with `claude plugin eval` in Claude Code or the `skill-creator` skill's forward-testing in Codex.
2. **Rewrite**: List every behavior each file asks for, with its conditions, exceptions, reasons and quoted phrases. Write the shortest file that asks for the same list: one home per behavior, sections in the order a run meets them and no closing list that restates earlier steps. Keep the description and every phrase in quotation marks word for word unless the user asked to change them, since triggering depends on that wording.
3. **Rerun**: Run the same cases and compare case by case. A gap no larger than the spread between the baseline's own runs is no result. When a case drops, restore the dropped text it exercises and rerun that case.
4. **Report**: Give each file's word count before and after, what the rewrite dropped, grouped by kind, and each case's result. When the skill has no eval cases or they could not run, say the cut is unverified and name a prompt that would exercise each dropped group.
