---
name: rethink
description: Use when the user asks to review or rethink a PR, branch, commit, plan, proposal or design, or asks whether it is the proper fix, solves the right problem, takes the right approach or could be simpler — answer those three questions with evidence before any finding on its details
argument-hint: "[PR number or URL, branch, commit, plan, or proposal — omit for the work in progress]"
---

# Rethink a change or proposal

A change or proposal can be right in every detail and still be the wrong one. Answer three questions about it before any finding on its details.

## Find the target and its intended outcome

Rethink what the arguments name. With no arguments, take the target from the user's request. When the request names none, rethink the work in progress in this session.

Read the whole target. Identify the intended outcome from where it is stated: the ticket and its comments, the PR description, the commit messages, the plan's stated goal or the user's request. When nothing states one, say what you inferred and from what.

## Answer the three questions

Answer each question separately, including when you have no concern. Cite the evidence for each answer: a `file:line`, a command and its output, or a source. If you can't tell, say what would settle it.

1. **Does it solve the right problem?** Treat the stated goal as a claim: a ticket can name a fix instead of a problem. Explain the problem so a reader who hasn't opened the target can follow it: who hits it, and what happens if nothing is done. Compare the behavior before and after with the intended outcome. For a bug, trace the failure to its cause and check whether the fix addresses that cause everywhere it reaches. Say whether it is worth solving for this project: a real problem can still be one it doesn't need solved.
2. **Is it the right approach?** Use `best-practices` on the underlying problem first, unless the problem involves only this repo's own logic. Compare the target with the viable alternatives under the repo's constraints. Always include doing nothing and removing the behavior that causes the problem, with what each costs. Say which tradeoff matters most and which common gotchas apply here.
3. **Is there a simpler way?** Show what could be removed or reused with the requirements still met, naming the hunk, step, helper or platform feature. List each case the target handles with the evidence that it occurs in real input, and say which are not worth handling and what dropping each costs. If the complexity is necessary, say why, and check the benefit it claims against the simplest version.

## Report

Lead with the verdict in one line, then all three answers in order. When doing nothing or removing the behavior would be simpler and the choice depends on whether a use matters to the user, ask that right after the verdict, with what each choice costs.

After the third answer, continue with the review the user asked for. When the first or second answer is no, end the report at the third answer instead: findings on the details of something that should be redone or dropped are wasted.

## Work from this session

When the target was written or proposed in this session, your reasoning for it is already in context and argues for it. Give a subagent (`Agent` in Claude Code, `spawn_agent` in Codex) the target, the intended outcome and the three questions as written above, without that reasoning. Report its answers as it gave them, then say where you disagree and why.
