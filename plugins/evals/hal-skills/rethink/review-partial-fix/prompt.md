---
description: "Needs `--scaffold --allow-tools 'Bash(git:*)' WebSearch WebFetch`. The fixture's branch names no issue; the one it answers sits under `docs/issues/`. It fixes the monthly report but leaves the CSV export wrong, and adds a one-caller policy class where one line in the shared `order_amount` would fix both. skill-fired: a plain review request fires the skill without naming it. export-still-wrong: the review says the reported problem is only partly fixed. simpler-named: the review names the smaller fix. Read the last two across arms: the without arm is a plain review. `git` fails inside the eval sandbox, so both arms read the files instead of a diff. Baseline, 3 runs per arm on claude-opus-5-5, Sonnet judge: skill-fired 3/3; export-still-wrong with 3/3, without 3/3; simpler-named with 3/3, without 3/3. A plain review already finds both, so this case guards the trigger and the two findings, not a gain over the baseline."
plugins: ["../../../../../skills"]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, Bash, WebSearch, WebFetch]
---

Review the `fix-refund-totals` branch against `main`.
