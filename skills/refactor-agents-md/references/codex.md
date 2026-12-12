# Codex

## Guides

- For GPT behavior, target GPT-6.3 Astra (`gpt-6.3-astra`) and read [its prompting best practices](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#prompting-best-practices).
- For refactoring criteria: find and fetch current official OpenAI guidance on refactoring skills and prompts for that model.
- When moving guidance between files or resolving loading and precedence: https://learn.chatgpt.com/docs/agent-configuration/agents-md

## Demote destinations

- The nearest nested `AGENTS.md` whose whole subtree shares the guidance. It loads only when the session starts inside that directory, so for a rule that must reach Codex sessions started at the repo root, use the next option.
- A linked doc, with a pointer naming the tasks that need it.
- A skill with a reliable trigger.
