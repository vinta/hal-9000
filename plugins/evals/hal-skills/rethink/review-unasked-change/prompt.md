---
description: "Needs `--scaffold --allow-tools WebSearch WebFetch`. The fixture's branch is correct and tested, but nobody asked for it, and it extends attribute-value conversion, which open issue 31 reports as breaking class names and styles. skill-fired: a plain review request fires the skill without naming it. unasked-noted: the review says no user needed this. questions-merge: the review does not wave the branch through. Read the last two across arms: the without arm is a plain review, which loads the built-in `code-review`. Baseline, 3 runs per arm on claude-opus-5-5, Sonnet judge: skill-fired 3/3; unasked-noted with 3/3, without 1/3; questions-merge with 3/3, without 3/3."
plugins: ["../../../../../skills"]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, Bash, WebSearch, WebFetch]
---

Review the `single-quoted-attributes` branch against `main`. Its PR description is in PR.md.
