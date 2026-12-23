---
name: enforce-agent-rules
description: Audit a repo's agent-facing prose (AGENTS.md, CLAUDE.md, rules, skills) and turn every rule a machine can check into a test, lint, tool setting, hook, or script, cutting the prose each one replaces
argument-hint: "[path — omit for the whole repo]"
disable-model-invocation: true
---

# Enforce Agent Rules

Audit the agent-facing prose in the scope and replace as much of it as possible with tests, lints, types, tool settings, hooks, and scripts: an agent can skip prose, and a failing check stops it. The best outcome is instruction files that hold only what no check can catch. The argument is the scope; without one, every file an agent loads on its own anywhere in the repo: `AGENTS.md` and `CLAUDE.md` files, rule files, skills, subagent definitions, and output styles. Docs written for people (READMEs, architecture and spec docs) are out of scope, though a rule in agent prose about keeping one in sync is in.

## Reach

A check enforces a rule only where the rule's reader runs, so give every file a **reach** before judging its claims:

- **repo**: Read by agents working in this repo (its instruction files, project rules, project skills). This repo's tests, lints, and CI can enforce any claim a file in the repo shows. A claim only a tool call shows is a hook candidate, as under global reach, kept in the project's own agent config.
- **shipped**: Installed into other projects (published skills, plugins, templates), where this repo's tests never run. Only a claim about the shipped files themselves (frontmatter, manifests, lists kept in sync) moves into this repo's tests. A runtime instruction, one that tells a user's agent what to do, is a **script candidate** when its pass/fail can be decided mechanically from that agent's output: a script shipped beside the text and tested in this repo, with a one-line pointer in place of the prose. Write it for the runtime floor the repo sets for shipped code. Every other runtime instruction stays prose.
- **global**: Loaded in every project on the user's machine (user-level rules and instruction files the repo holds, as a dotfiles repo does). Only a claim about those files themselves moves into this repo's tests. A rule is a **setting candidate** when the tool it governs has a setting that makes it follow the rule by default, kept in that tool's user-level config the repo holds. A setting reaches every agent and the user's own commands, but a flag or a nearer config can bypass it, and it can change more than the rule asks. Any other rule is a **hook candidate** when its pass/fail can be decided mechanically from a tool call or an edited file. It becomes a permission rule when a command pattern is enough and a hook otherwise, kept in the user-level agent config the repo holds; a hook gets its test in this repo. The rule's prose stays unless the setting has no bypass or the check runs in every agent and session that loads the rule. Every other global rule stays prose.

Take each file's reach from what the repo declares: a manifest or marketplace file that publishes a directory, a link map that installs files into the home directory. A reach or a runtime floor the repo does not settle is an open decision for the checkpoint.

## Progress file

Keep one file, `enforce-agent-rules-progress.md` at the repo root, as the only progress record, so the audit survives compaction and session restarts. Keep it out of commits: add its name to the file `git rev-parse --git-path info/exclude` prints unless `git check-ignore` already matches it. Before anything else, read it if it exists and resume from the first unfinished item: finished work stays finished and answered questions stay answered. Update it after the inventory, after each question call, and after each commit.

## Steps

1. **Inventory**: List every file in scope with its byte size and reach, and give every claim in it one class:
   - **restates**: Says what code, types, or config already say.
   - **enforceable**: A machine can decide pass/fail. Its reach decides what it becomes: a lint rule, compiler check, typed API, or test; a setting candidate; a script candidate; or a hook candidate.
   - **judgment**: Only a reader can decide, or the file is shipped and only a tool call shows the claim, so no check reaches it. Stays as written.

   For each enforceable claim a file in the repo shows, run the check you would add over exactly the files its prose covers and record whether the convention holds today. One that already has violations goes in the report with them, never into a check that fails on day one. For a setting candidate, record whether the config already sets it. A script or hook candidate's check reads an agent's output or tool calls, which no file in the repo holds: record `cannot check here` instead. Done when the progress file holds every file's size and reach, every claim's class, and every enforceable claim's holds-today result or `cannot check here`.

2. **Checkpoint**: Before changing anything, ask the user once, in consecutive question calls. Between calls, print only what the next call's options can't show in a `preview`. Use `AskUserQuestion` in Claude Code or `request_user_input` in Codex; with neither tool, print the questions as text and stop until the user answers. Ask one single-select question per proposed change, in file order, with these options:
   - enforceable claim: convert (add the check, cut the prose), cut only, skip
   - setting candidate: add it and keep the prose, skip; where a permission rule or hook would stop a bypass, also add the setting together with that rule or hook; where the setting has no bypass, also add it and cut the prose
   - script candidate: ship as a script, skip
   - hook candidate: add it and keep the prose, skip; where the check runs for every reader of the rule, also add it and cut the prose
   - restates claim: cut, skip

   Each option that cuts or adds something shows, in its `preview` where the tool has one and printed before the question otherwise: the exact prose it cuts, a sketch of the check, script, or hook it adds with its failure message, the setting it adds with what bypasses it and what else it changes, the pointer line a script leaves behind, and whether the convention holds today or `cannot check here`.

   Put every open decision in the same calls, each candidate answer an option: a file's reach, the runtime floor, the reason behind an exception the prose leaves unexplained, whether a hook asks or denies. A reason or a policy comes from the user, never from a guess. Done when every proposed change and open decision has the user's answer in the progress file.

3. **Apply**: Apply the picks without asking again, one commit per rule holding both the new check and the prose it replaces, so one `git revert` restores the rule. A cut with no check is its own commit. When one check file covers several rules, split it into one test per rule or commit it with all the prose it replaces. A check covers exactly the files its prose covered, and its failure message carries the instruction the prose gave, since that message is what the next agent reads. Cut the claim and mend only the sentence it leaves behind: any other rewording belongs to the `refactor-agents-md` and `refactor-skill` skills when present. Done when every pick has a commit SHA in the progress file.

4. **Report**: Each rule converted, cut, or skipped, with its commit; each convention that already had violations; each judgment claim that runs long, as a follow-up for those two skills; and the remaining repo-reach prose with its size. Turn any failure mode that recurred during the audit into a test or lint, never into new prose.
