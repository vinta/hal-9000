---
name: fuck-over-engineering
description: Use when the user asks to simplify code, find unnecessary code or dependencies, or audit a repository, directory, module or file for over-engineering. Skip diff reviews and bug hunts.
argument-hint: "[path, module, or area — omit for whole repo]"
---

# Find and remove over-engineering

Reduce what readers must understand while preserving behavior. A concept is anything readers must learn to change the code, such as a module, type, function, flag, option, layer or dependency.

Use `AskUserQuestion` in Claude Code or `request_user_input` in Codex when available. Otherwise ask in plain text.

## Identify the scope

Read the requested scope before judging it. Default to the whole repository. Split the audit among subagents if it won't fit in context.

Leave correctness, security and performance findings to a code review. Preserve trust-boundary validation, data-loss handling, security and accessibility. Keep at least a smoke test or assertion-based self-check. Include tests in a finding only when deleting their target or when the user's scope names them. When rewriting tests, keep every fact they check. Drop an assertion only when a stricter one covers it.

## Classify cuts

A cut must remove lines or concepts. Moving code between files alone saves neither. Favor a few substantial cuts.

- `delete`: Remove dead code, unused flexibility, speculative features or unreachable branches without replacement.
- `reuse`: Replace custom or near-duplicate code with a helper already in the repo or an installed dependency. Name the helper.
- `stdlib`: Replace custom code or a dependency with a standard library function. Name the function.
- `native`: Replace code or a dependency with a platform feature. Name the feature.
- `yagni`: Look for abstractions with one implementation, factories with one product, wrappers that only delegate, files with one export, unused settings or flags and layers with one caller.
- `shrink`: Show the same logic in fewer lines with no loss of readability. A two-line saving qualifies only if it removes a concept.

## Verify each finding

- **Usage**: Cite caller or implementation counts. Trace dynamic dispatch, entry points, hooks and tests beyond text matches. Report uncertain counts as unknown. When a cut rests on something rarely happening, count it over all available history and give hits out of total. A published package can have external callers, so keep public exports unless you have evidence beyond zero internal callers.
- **Unreachable inputs**: For an unreachable branch or unset flag, cite what rules out the input. Check upstream validation, all assignment sites or the commit that introduced it.
- **Replacements**: Check that the replacement preserves behavior. For `stdlib` and `native`, verify the feature and its availability in supported versions against current docs, using `find-docs` when available. Cite the feature and version.
- **Lost behavior**: List what the removed lines do beyond the main path, such as error handling, messages and saved progress. Run `git blame` on them and read every bug-fix commit it names, because dropping a fix brings its bug back. Keep each behavior in the replacement. Unless it is behavior to preserve, you may instead add `Loses: <behavior>` to the finding so the user can decide. A cut that loses behavior must also remove a concept, because fewer lines alone don't justify a loss.
- **Coverage**: Passing checks and identical output prove only what they cover. Before replacing code, break it in a copy to see whether a check fails. If none fails, run the old and new code on the same inputs, including cases the current data lacks.
- **External effects**: Where code declares resources, schemas or scheduled jobs, state what each cut would change outside the repo or what remains unknown. Removing or renaming a declaration can destroy or replace the underlying resource.

## Report ranked cuts

Rank by how much less a reader must understand. Break ties by lines saved. Give each finding one numbered line, omitting the replacement for `delete` and `Loses` when nothing is lost.

`N. <tag>: <what to cut>. <replacement>. <evidence>. Loses: <behavior>. [path:line]`

- `1. yagni: AbstractRepository with one implementation. Inline it. 1 subclass, 3 call sites typed to the base. [repo.py:88]`
- `2. reuse: hand-rolled slugify. python-slugify is installed, slugify(). 1 caller. [utils/text.py:10-31]`
- `3. delete: retry wrapper around an idempotent local call. 0 callers outside its own test. [src/net.py:52-71]`

End the proposal with `net: -<K> concepts, -<N> lines, -<M> deps possible.` Count each finding that removes a concept once toward `K`. If nothing qualifies, reply `Lean already. Ship.`

## Apply the user's picks

For an audit-only request, stop after the report. Otherwise honor prior selections and offer remaining choices in ranked batches. Apply only the user's picks.

Run the project's checks before the first cut and after each one. If a cut breaks a check, revert just that cut and report it. Edit a check only to follow a renamed or removed interface, or to drop behavior the user agreed to lose. Where no check covers the replaced code, add a test or rerun the old and new code on the same inputs. Preserve unrelated edits and leave pre-existing failures alone.

For external declarations, passing checks alone can't verify the effect. Compare the tool's plan, diff or dry run with the finding. Revert and report a cut that causes unexpected changes. Mark any cut you couldn't preview as unverified.

Rerun checks after any reverts and compare the results with the baseline. Report retained cuts separately from proposals, with their actual `net: -<K> concepts, -<N> lines, -<M> deps.`
