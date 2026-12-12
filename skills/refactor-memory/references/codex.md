# Codex memory

## Target and evidence

Follow the active session's update contract. Use the directory the user or session specifies. Otherwise check the [Codex memory guide](https://learn.chatgpt.com/docs/customization/memories.md#local-memory-storage), client and effective settings to identify the active store under `$CODEX_HOME` (default `~/.codex`). Check for both `memories/` and `memories_v2/`. During migration, the client can write to both while reading from only one.

Before promising a change, state whether the session permits direct application or writing an update note. For note-only updates, describe the action as submitting a request and reserve completion claims for verified generated results.

Storage is shared across projects by default. Unless the user names another scope, audit the current project's entries and applicable user preferences. A directory argument selects storage, not an all-project audit. Expand to the whole store only when requested, and preserve the scope of project-specific claims.

Use the supplied summary or read the active store's summary. For stores with `memory_summary.md` and `MEMORY.md`, search `MEMORY.md` for the selected project, paths and topics. For other layouts, locate the corresponding entries using the session's guidance. Read matching sections in full and follow evidence references as needed to verify claims. For a whole-store audit, inventory the full registry. Compare with applicable `AGENTS.md` files and the repositories the entries describe.

When the update mechanism uses change notes, inspect relevant existing notes alongside generated memory. Honor explicit superseding requests within their selected scope, preserve unrelated decisions, and avoid resubmitting an unchanged request.

An entry is a claim or coherent group of claims, not an entire generated file or historical transcript. Identify entries by section and claim text as well as path so a regenerated file's line numbers do not become the only locator.

## Recall and promotion

Check summary hooks against registry entries, duplicates across sections, project scope, and evidence references. Use session-defined formats and limits; Claude's topic-file mapping and startup limits do not apply. Propose changes to generated summaries through the update mechanism below.

When promoting a memory, read the `refactor-agents-md` skill and apply its criteria for what belongs in the destination file. Put universal instructions in the Codex home's `AGENTS.md`, project-wide instructions in the project's `AGENTS.md`, and directory-specific instructions in the nearest applicable nested `AGENTS.md`.

## Decisions

For unresolved outcomes or contradictory claims, use `request_user_input` when available. Use plain text when the tool is unavailable or the question requires permission.

## Application and verification

Treat memory files as generated state. Follow the active session's authorized update mechanism instead of editing `MEMORY.md`, summaries, or historical evidence directly. If the session permits only change notes, write a small `<timestamp>-<short-slug>.md` file in its designated notes directory, such as `extensions/ad_hoc/notes/`. Record the selected entries, scope, exact removals or replacements, and evidence. Discover this contract from the session; do not assume the notes extension exists everywhere.

If no authorized update mechanism is available, deliver the concrete change list and state that it has not been applied.

Re-read the written note or other update result. Verify generated memory only after consolidation is observable: check that selected claims changed in the targeted generated entries and their derived recall references. A matching claim in preserved rollout summaries, session records, or earlier change notes alone does not mean deletion failed. Report "change note written; consolidation pending" when only the note exists, and claim completion only when the generated result is verified. Preserve supporting history unless its removal is explicitly authorized by both the user and the update contract.
