# Codex

## Guides

- Target `gpt-6.3-astra` and read [GPT-6.3 Astra's prompting best practices](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#prompting-best-practices).
- Find and read current OpenAI guidance on revising `AGENTS.md`, skills and prompts for that model. Distinguish documented defaults from suggested experiments. When assessing broad style rules, preserve conventions and output formats the project relies on.
- For discovery, precedence or moves between files, check [how Codex loads instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md.md) against the active configuration and the directories where sessions start.

## Demote destinations

- Use the nearest nested `AGENTS.md` only if the rule applies throughout its subtree and Codex loads that file from every relevant starting directory. Check whether `AGENTS.override.md` takes precedence.
- Link a document from a file all relevant sessions load and name the tasks that require it. Use the root instructions to reach sessions started at the repository root.
- For a multi-step workflow, choose a skill with a reliable trigger.
