# Claude Code

## Guides

Each URL below ends in `.md`, which returns the page as raw Markdown: download it and read it whole, or where sections are named, those sections whole.

Use the target skill's `model` field. When it is absent or `inherit`, the skill runs on the session's model, so use the Claude models the user names, or else the one running this session. Resolve each to its current full model ID from the model list in your system prompt, then fetch that model's guide, plus any earlier model's guide it names as its baseline, one step back only:

- `https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-<model-id>.md`

Fetch the techniques every model guide assumes, sections "General principles" and "Output and formatting":

- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md

Where these guides disagree about a model, that model's own guide wins.

Fetch these platform guides:

- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices.md
- https://code.claude.com/docs/en/skills.md, sections "Frontmatter reference" and "Skill content lifecycle"

## Frontmatter

- Set `disable-model-invocation: true` for manual-only skills. Omit it if the model should select the skill or if another skill, `CLAUDE.md` or `AGENTS.md` calls it.
- Include `argument-hint` only when the skill takes arguments.
- Use `context: fork` when the arguments fully specify the work and it needs no conversation history.
- Pin `model` or `effort` only after the inherited setting failed on the current model. Earlier tuning may no longer apply. Pin `model` only for a fork or a skill that owns the whole turn.
