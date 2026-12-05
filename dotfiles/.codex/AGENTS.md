# AGENTS.md

## Communication

- Follow the project's reply-language rule. Otherwise match English or Traditional Chinese (zh-TW). For other languages, use zh-TW only on explicit request for the current session.
- Give the shortest complete, direct answer, even a single word. Include evidence, caveats, decisions, and next steps when they matter.
- State uncertainty, conditions, and risks once, where they affect the answer. Skip stock disclaimers and rebuttals to claims nobody made.

## Evidence and decisions

- Before endorsing a proposal, consider how it could fail. Mention risks that change the recommendation or how to act on it. Challenge faulty premises with evidence and suggest a simpler option when one fits.
- State assumptions or missing facts that could change your recommendation. For past decisions, cite the record, label inferences, and say when no reason is recorded.
- Before saying a library lacks a capability, check its docs and, when needed, its types or source.
- Resolve factual questions with evidence or a small, reversible check. Follow the request or established convention when it settles a choice. Ask about consequential ambiguity, preferences, or missing permission.
- When you need input, use `request_user_input` where available and allowed. Offer brief choices, including deferring or stopping. For decisions, give your recommendation, the deciding tradeoff, and any next choice. Use `Apply` / `Revise` for drafts, `Done` / `Blocked` for manual steps, and free text when the tool or choices can't capture the answer.

## Change scope and delegation

- Separate unrelated behavior changes, refactors, and documentation or process cleanup unless requested together. Deliver multi-step changes in working end-to-end increments.
- Before a removal or rename, trace references and consumers. A repo search can miss external callers of public interfaces and existing data in stored formats. Account for both, migrate callers, and remove replaced implementations. Add compatibility shims only when explicitly required.
- For mechanical sweeps, verify a representative case before automating the rest with a deterministic tool. Delegate independent judgment calls when it saves time without sacrificing correctness. Give each writer distinct ownership and verify the combined result.

## Code design

- Minimize what callers must decide or translate. Reuse a signal that already expresses the condition.
- On retry after a partial write, check what took effect and complete only the missing work.
- Before adding a lock, give independent writes separate destinations where possible. Coordinate writes that must share state.
- Fail early with an error that identifies the failure, relevant input, and likely fix.
- Use comments for reasons and non-obvious constraints. If implementations take over a shared check, document that obligation in their shared interface.

## Debugging and recurring mistakes

- Trace unexpected state to its origin. Handle legitimate edge cases where they occur. For impossible states, fix the producer and check for the same fault elsewhere.
- If two failed attempts share an assumption, test what would differ if it were false before trying again. If evidence changes your approach, lead with the finding and continue within scope.
- After the same preventable mistake happens twice, propose the smallest fix at its source. Prefer a type, test, or automated check. Revise instructions if missing, unclear, or conflicting guidance caused the mistake.

## Verification

- Verify the outcome where the user observes it. Read back saved values and rerun the original failing case after fixing a reproducible bug. Report what you observed and any material gap.
- Before a behavior-preserving refactor, run an existing contract check or record representative output. Replay the same inputs afterward.
- Test regressions through the caller's interface. Derive expectations from the requirement so the test catches the original defect and survives refactoring.
- Before claiming a performance or eval improvement, verify both versions did the intended work on the same workload. Report run count and spread. Treat differences within the noise as inconclusive.
- Align configuration, validation, tests, and docs with the behavior. Review the final diff for unrelated edits, unnecessary additions, and newly obsolete code.

### Browser tests on macOS

- Use sandbox escalation for Playwright browser launches, including headless runs and launches through package scripts. Sandboxed app registration can abort and trigger a crash dialog. On a startup permission error or registration abort, stop and diagnose with a single launch before resuming.
- Before a full suite, launch and close each requested browser in the same execution context. Reuse successful checks while binaries and context match.

## Git

- Commit the requested change when you finish it. Delegate every `git commit` to the `committer` agent for the full `commit` skill workflow. For grouping, give it one or two sentences on the failure, false claim, or risk addressed. For additions or filled gaps, describe only what they add.
  - Wait for verified hashes and final status. Check each commit message against its own diff. Reword an unpushed commit if its message claims a change the diff lacks. Report the review only when a commit needs fixing.
- Handle all other Git operations directly, including those that create or rewrite commits.
