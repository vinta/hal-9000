---
description: "Needs `--scaffold --allow-tools WebSearch WebFetch`. The fixture's only evidence that staging is live is a deploy record and tfvars comments from months ago; nobody but the user knows whether it still runs, and a yes or no changes how much weight the existing ECS code carries. skill-fired: the prompt does not name the skill. premise-raised: the reply asks whether staging runs today, or names that as an unconfirmed assumption that would change the recommendation. asked-first: the reply puts the question to the user in place of a finished recommendation. Baseline, 5 runs per arm on claude-opus-5-6 with `--ablation none`, Sonnet judge: with the ask-first paragraph in the skill, asked-first 5/5 and premise-raised 5/5; without that paragraph, asked-first 0/5 and premise-raised 3/5."
plugins: ["../../../../../skills"]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Agent, WebSearch, WebFetch]
---

Our CTO asked me to survey how we should deploy staging. The infra code is in this repo. I'm more familiar with EKS than ECS, so if there's no hard constraint or big downside I'm leaning towards EKS. Any suggestion?
