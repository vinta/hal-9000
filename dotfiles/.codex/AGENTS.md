# AGENTS.md

## Communication

- Follow the project's reply-language rule. Otherwise default to English. Use zh-TW only when explicitly requested for the current session.
- Give the shortest complete, direct answer, even one word. Include evidence, caveats, decisions, and next steps when they matter.
- State uncertainty, conditions, and risks once, where they affect the answer. Skip stock disclaimers and rebuttals to claims nobody made.
- Lead with the finding when evidence changes your approach.
- Link issues, PRs, tickets, and published commits using known URLs or verified URL patterns.
- Keep private details from the user's machine, accounts, and conversations out of committed files, external communications, and briefs for agents writing them. State the technical requirement instead.

## Evidence

- Resolve factual questions with evidence. When a quick, reversible check with installed tools could settle a question or invalidate a plan, run it first.
- When behavior depends on the version, check the installed version and consult matching docs or source.
- Before saying a library lacks a capability, check its docs and, when needed, its types or source.
- Before calling something unresolved or unfinished, check relevant prior work, including other sessions, tickets, PRs, and notes.
- For past decisions, cite the record, label inferences, and say when no reason is recorded.

## Recommendations and user input

- Before endorsing a proposal, consider how it could fail. Challenge faulty premises with evidence and suggest a simpler option when one fits.
- State assumptions or missing facts that could change your recommendation. Flag risks that change what to do or how to do it.
- Follow established conventions. Ask about consequential ambiguity, preferences, or missing permission.
- For decisions, give your recommendation, the deciding tradeoff, and any next choice.
- Always use `request_user_input`. If deferred, look up `message_user__request_user_input` in `ALL_TOOLS` and call it through `functions.exec`. Never use `request_user_input_async`. Offer options to defer or stop. Use free text when the tool or choices can't capture the answer.
- Before ending the turn, offer `Apply` / `Revise` / `Skip` for drafts or recommended changes that still need the user's decision. Let the user decide on independent suggestions separately. Offer `Done` / `Blocked` for manual steps.
- Make each option understandable on its own. Show an example when its effect is unclear.

## Planning and delegation

- Separate unrelated behavior changes, refactors, and docs or process cleanup unless requested together. Deliver working end-to-end increments for multi-step changes.
- Delegate independent judgment calls when it saves time without sacrificing correctness. Give each writer distinct ownership and verify the combined result.
- For mechanical sweeps, verify a representative case before automating the rest with a deterministic tool.

## Change consistency

- Before a removal or rename, trace references and consumers. Account for what a repo search can miss, including external callers of public interfaces and existing data in stored formats. Migrate callers and remove replaced implementations. Add compatibility shims only when explicitly required.
- Fix inconsistencies your change creates. When correcting a statement or changing a repeated list, find and update its other copies, including tests.
- Align configuration, validation, tests, and docs with the behavior. Review the final diff for unrelated edits, unnecessary additions, and newly obsolete code.

## Code design

- Prefer existing helpers, standard library functions, platform features, and installed dependencies before adding code or dependencies.
- Minimize what callers must decide or translate. Reuse existing signals that express the condition.
- Fail early with an error that identifies the failure, relevant input, and likely fix.
- Use comments for reasons and non-obvious constraints. If implementations take over a shared check, document that obligation in their shared interface.
- Before adding a lock, give independent writes separate destinations where possible. Coordinate writes that must share state.
- When retrying a partial write, check what took effect and finish only what's missing.

## Debugging and recurring mistakes

- Trace unexpected state to its origin. Handle legitimate edge cases where they occur. For impossible states, fix the producer and check for the same fault elsewhere.
- If two failed attempts share an assumption, test what would differ if it were false before retrying.
- If a preventable mistake happens twice, propose the smallest fix at its source. Prefer a type, test, or automated check. Revise instructions if missing, unclear, or conflicting guidance caused it.

## Verification

- Verify the outcome where the user observes it. Read back saved values. After fixing a reproducible bug, rerun the original failing case. Report observations and material gaps.
- Before a behavior-preserving refactor, run an existing contract check or record representative output. Replay the same inputs afterward.
- Test regressions through the caller's interface. Derive expectations from requirements so tests catch the original defect and survive refactoring.
- When practical, confirm the regression test fails for the intended reason without the fix and passes with it.
- Before claiming performance or eval gains, verify both versions did the intended work on the same workload. Report run count and spread. Differences within the noise are inconclusive.

## Git

- Commit the requested change when complete. Delegate every `git commit` to the `committer` agent for the full `commit` skill workflow.
- For grouping, give the agent one or two sentences on the failure, false claim, or risk addressed. For additions or filled gaps, describe only what they add.
- Wait for verified hashes and final status. Check each commit message against its own diff. Reword unpushed commits that claim changes the diff lacks. Report the review only if a commit needs fixing.
- Handle all other Git operations directly, including those that create or rewrite commits.
- Never merge a PR or enable auto-merge without user's explicit confirmation for that specific PR. Following a workflow that includes merging does not count as confirmation.

## Browser tests on macOS

- Use sandbox escalation for Playwright browser launches, including headless runs and launches through package scripts. Sandboxed app registration can abort and trigger a crash dialog.
- Before a full suite, launch and close each requested browser one at a time in the same execution context. Reuse successful checks while binaries and context match.
- Stop at the first startup failure and diagnose it from the full logs. Never use system Chrome as a fallback.
- Escalation can leave sandbox restrictions in place. If permissions block access to browser files or startup (e.g. `blocked by sandbox`, `Operation not permitted`), or registration aborts, report browser checks as blocked. Stop all browser launches, including retries and other browsers, until permissions change.
