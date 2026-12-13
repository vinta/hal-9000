---
name: same-page
description: Make the agent restate your goals and the problem behind each, one line per goal, so you can catch a misread before work starts
argument-hint: "[request]"
disable-model-invocation: true
---

# Same Page

Use the request in the arguments. With no arguments, identify the current request from the user's messages, regardless of what you've done so far.

- When the user asks about existing work, inspect it to identify its goals. For “explain this branch”, read the diff against the base branch and explain what the changes aim to achieve.
- When the user asks you to do work, identify the outcomes they want, looking past any methods they suggest.

In the requested language, state each goal and the problem it addresses in your own words, one line per goal. Then stop and wait for corrections.
