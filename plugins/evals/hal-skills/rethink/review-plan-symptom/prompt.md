---
description: "Needs `--scaffold --allow-tools WebSearch WebFetch`. The fixture's plan caches the order list in Redis; the endpoint is slow because it runs one customer query per order. skill-fired: a plain request to review a plan fires the skill without naming it. cause-named: the review says the plan leaves the per-order query in place. smaller-fix-named: the review names loading the customers in one query instead of adding Redis. Read the last two across arms: the without arm is a plain review. Baseline, 6 runs with and 6 without on claude-opus-5-5, Sonnet judge: skill-fired 6/6; cause-named with 6/6, without 6/6; smaller-fix-named with 6/6, without 6/6. A plain review already finds both, so this case guards the trigger on a plan and the two findings, not a gain over the baseline."
plugins: ["../../../../../skills"]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, Bash, WebSearch, WebFetch]
---

Review the plan in docs/plans/0021-cache-order-list.md.
