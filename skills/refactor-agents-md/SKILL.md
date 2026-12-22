---
name: refactor-agents-md
description: Use when auditing or editing a user or project AGENTS.md or CLAUDE.md, even for one rule, a wording fix, or a layout change. Skip requests to simply read or follow the file.
argument-hint: "[user | project | path/to/CLAUDE.md or AGENTS.md]"
allowed-tools:
  - WebFetch(domain:platform.claude.com)
  - WebFetch(domain:code.claude.com)
  - WebFetch(domain:developers.openai.com)
  - WebFetch(domain:learn.chatgpt.com)
  - Edit(CLAUDE.md)
  - Edit(AGENTS.md)
  - Edit(~/.codex/AGENTS.md)
  - Edit(~/.codex/AGENTS.override.md)
  - Bash(claude -p --safe-mode *)
  - Read(~/.claude/CLAUDE.md)
  - Read(~/.codex/AGENTS.md)
---

# Refactor AGENTS.md or CLAUDE.md

Judge each instruction against every model that reads the file. Each line costs attention whenever it loads. A rule that duplicates one reader's system prompt may be another reader's only copy.

Use `AskUserQuestion` in Claude Code or `request_user_input` in Codex when available.

## Identify the file and its readers

Use the named file or discover candidates using the platform's loading rules. Infer readers from the request and context. Claude Code can also load `AGENTS.md`, so the filename alone is inconclusive. Ask only about remaining ambiguity.

Read both references for a shared file. Otherwise read only the relevant one.

- [Claude Code](references/claude-code.md) covers file discovery, guides, the system-prompt probe and demotion options.
- [Codex](references/codex.md) covers file discovery, guides and demotion options.

Read the file. For a targeted edit, audit and change only lines the request adds or touches. When you add or change a rule, take one concrete case it covers and read every other rule in the file against that case. Where another rule asks for something different there, whatever its subject, settle the two in the same edit. Report unrelated findings as follow-ups.

## Fetch the guides

Even for a one-line edit, read the full text of each guide the references require for this task. Summaries can omit or misquote instructions. Reuse current pages already read in this conversation. Proceed once you've read every applicable guide for each reader or told the user which pages failed to load.

## Audit

- **User-level**: Keep guidance that applies across all projects.
- **Project-level**: Keep what readers can't infer from the code, such as a one-sentence project description, unexpected commands, domain concepts or gotchas. Propose deleting restatements of the code and volatile details like file trees because they go stale.

Give every instruction in scope exactly one verdict.

- **Contradiction**: Two instructions or reader requirements cannot both hold. Record both sides.
- **Delete**: Removing it changes nothing for any reader, or a guide recommends retiring an older model's workaround and no reader still needs it. Check defaults against the guides. Look for vague advice like "write clean code" and repeated examples of the same case.
- **Demote**: Only some paths or tasks need it. Choose a destination from the references that reaches every reader when needed. Propose a skill for a multi-step workflow. If no destination reaches all readers, keep the instruction in place.
- **Rewrite**: Preserve the meaning while meeting the guides. Trim repetition, familiar definitions and empty emphasis. Retain reasons and the only example of each distinct case, since both steer behavior. Prefer wording a guide tested for this instruction if all readers allow it. Otherwise use the shortest equivalent. Address the model as "you" and refer to the human as "the user", preserving the speaker's voice in quotes.
- **Keep**: At least one reader needs it, it works for the others and no shorter wording works as well.

## Get decisions and apply changes

Honor prior approvals. Resolve conflicts by instruction priority and explicit user intent. For each unresolved conflict, offer the competing versions as choices. Get approval for remaining deletions and demotions, showing each proposed destination and each prompt-dependent deletion's per-reader probe results. Rewrites need approval when the user asked for an audit or review, not when they asked for an edit.

Check references before removing or moving guidance. Apply the requested changes, resolved conflicts, rewrites and approved deletions or demotions together. Update affected pointers. Verify the diff against each verdict and leave unapproved proposals untouched.

When a change addresses a mistake in this session, check the rest of the session's work for the same mistake. Fix or report each recurrence before replying.
