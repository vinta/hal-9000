# Codex skill guidance

Reuse current guidance already fetched in the conversation; fetch missing guidance needed for the audit:

- Read [GPT-6.3 Astra's prompting best practices](https://developers.openai.com/api/docs/guides/latest-model/gpt-6.3-astra.md#prompting-best-practices) for `gpt-6.3-astra`.
- Find and read current OpenAI guidance on refactoring skills and prompts that applies to GPT-6.3 Astra.

Apply these checks within the requested scope:

- **Triggers**: Keep descriptions short and specific to the workflow. Check overlap or conflicts with other available skill descriptions; broad topic matches and repeated emphasis can load irrelevant skills, and long descriptions may be shortened.
- **Invocation**: For manual-only skills, set `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. Explicit `$skill` invocation still works.
- **Progressive disclosure**: For multiple workflows, keep the root a minimal router with explicit conditions for reading supporting files. Match required reading to the task.
- **Workflow**: Preserve constraints and completion criteria while removing prescribed steps, ordering, or review stops that do not serve correctness or an explicit user boundary. Continue authorized work through verification.
- **Model audience**: Judge defaults against each model that uses the skill. Keep guidance any supported model still needs.
