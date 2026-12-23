---
name: refactor-memory
description: Use when auditing or cleaning up existing Claude Code or Codex memories, including corrections, reorganization and promotion to standing instructions. Skip simple recall, new memories and standalone CLAUDE.md, AGENTS.md or rules edits.
argument-hint: "[scope | path/to/memory/dir]"
allowed-tools:
  - WebFetch(domain:code.claude.com)
  - WebFetch(domain:learn.chatgpt.com)
  - Read(~/.claude/**)
  - Edit(CLAUDE.md)
  - Edit(AGENTS.md)
  - Edit(~/.claude/projects/*/memory/**)
  - Edit(~/.codex/memories/**)
  - Edit(~/.codex/AGENTS.md)
  - Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/check_index.py *)
---

# Refactor Claude Code or Codex memories

Keep decisions, corrections and measured gotchas that a lookup would miss. Apply only the changes the user selects.

## Identify the memory store and scope

Use the requested scope and directory or the active platform's defaults. Read the relevant references before reading memories. Ask only about remaining ambiguity.

- [Claude Code](references/claude-code.md) covers project topics, the index, promotion and direct edits. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/check_index.py <memory-dir>` before and after edits.
- [Codex](references/codex.md) covers shared storage, project filtering, promotion and session-authorized updates.

State the storage location and audit scope. Preserve project boundaries in shared stores. Limit targeted edits to the requested entries and affected references. Report unrelated findings as follow-ups.

## Fetch the guides and check the evidence

Read the applicable sections of each linked memory guide in full. Reuse current pages already read in this conversation. If a guide fails to load, identify it and flag conclusions that depend on it.

Inventory entries as the reference directs. Check claims against applicable instructions, repository files, Git history and current vendor docs.

## Audit

Give every entry in scope exactly one verdict, with its location and evidence.

- **Contradiction**: A claim conflicts with another memory, a current instruction or the code it describes. Record both sides.
- **Delete**: No future action depends on it, or a `CLAUDE.md`, `AGENTS.md` or rules file its readers load already says it. Look for completed work, settled questions and facts you confirmed a lookup would recover. Delete outright without leaving a completion or sync record.
- **Rewrite**: The claim is sound but its recall cue disagrees with the body, a reference is broken, a date is relative, duplicate entries should merge or part of it repeats one of those files.
- **Promote**: A standing instruction changes future behavior and is missing from its destination. Name the destination using the platform reference. Use a skill for a multi-step workflow. Tool behavior alone doesn't qualify.
- **Keep**: The entry earns its place in the index or summary as written. For a preference or working rule, quote the closest line in those files and name what the entry adds.

Run the platform's index or summary checks. Check discoverability, project scope, duplicate claims and evidence links. Propose layout changes where needed.

## Get decisions and apply changes

Honor prior approvals within scope. Offer both sides of each unresolved contradiction as choices. Number the remaining deletion, rewrite and promotion proposals with evidence, destinations and layout changes. Use the reference's question tool only for unresolved choices.

Check incoming references before moving or removing entries. Apply selected changes through the authorized mechanism without asking again. Verify that a promoted instruction reaches its readers before removing the memory. Update affected references and verify each outcome using the platform's checks. Report pending consolidation separately from completed changes.

When a change addresses a mistake in this session, check the rest of the session's work for the same mistake. Fix approved recurrences and report the rest.
