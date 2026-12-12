---
name: blindspot
description: Use when the user asks for a blindspot pass, wants to find unknown unknowns or signals unfamiliarity with a domain, tool or codebase area ("never used X", "first time doing Y", "no idea where to start", "don't know what I don't know") before starting work. Use best-practices for tool recommendations and grilling to stress-test decisions.
argument-hint: "[unfamiliar topic, tool, or codebase area]"
allowed-tools:
  - WebSearch
---

# Find the user's blind spots

Surface questions the user hasn't thought to ask and assumptions they left unstated or got wrong.

Give the user enough context to write a better prompt. Let them choose what to explore while leaving decisions open. Save tutorials and plans for separate requests.

## Research what the request leaves out

Look for what a practitioner would consider before starting. Verify facts yourself. Asking the user for something the repo or docs already answer wastes a round.

- **Goal** — Trace the request back through the project's records, asking what each goal serves. Start with the broadest question still open.
- **Premises** — Turn assumptions in the request, design docs, decision records and past choices into questions. These can reveal alternatives that API docs and pitfall searches miss.
- **Other fields** — Describe the work as an action. A quarterly review might mean persuading busy people that one thing caused another. Look for fields that do that work and borrow their methods in the user's language.
- **Repository** — For existing patterns, conventions and related solutions, use `Explore` in Claude Code or an `explorer` subagent in Codex.
- **Tools and domain** — Use `find-docs` for current APIs and configuration. Search for "X gotchas" or "X common mistakes" with `WebSearch` in Claude Code or `web_search` in Codex. Issue threads and postmortems often cover failures that introductory docs miss.

Before presenting findings, trace each area that could change the ranking to a source or premise. Flag gaps where research turned up nothing. Ground every factual claim in what you checked. A question can rest on the premise it examines.

## Show the findings before asking

Show the findings in one reply before asking any questions. Keep each reply and the final handoff under a page. Start with bullets naming assumptions and missing information that could change the approach. Keep points the user can settle with a short answer in those bullets. Turn questions needing investigation into numbered areas.

Rank areas by level, then by how much each answer could change the remaining questions.

- **Purpose first** — What is this for? What would count as better?
- **Design next** — What forms could it take? Who owns what? For example, should a model classify cases that rules can't settle or rewrite the text?
- **Implementation last** — Which APIs, limits, schemas, code boundaries or tools matter? For example, does the provider accept a string enum as the root schema?

Give implementation details their own numbers only once higher-level questions are settled. Until then, mention each relevant detail in one line under the question it affects.

Give each area one paragraph with the question an expert would ask, the usual answer and why, what makes it matter here, and the source or premise. Where the request already follows common practice, say so in one line. If nothing significant is missing, say so and hand off. Inventing concerns erodes trust.

## Ask where to explore

Use `AskUserQuestion` in Claude Code or `request_user_input` in Codex when available.

Offer the top unexplored areas by number and name, plus "Enough, hand off". Give each a one-line reason to explore it. Offer only areas already explained, without a "(Recommended)" label. Accept any area number in free text.

In the first round, also ask a past-tense premortem question such as "It's three months later and this failed. What broke?" Treating failure as a given invites a concrete explanation. The answer may reveal the real goal, so update the ranking. Add one question about the user's goal or familiarity only if research left it unclear.

Wait for the user's choice. If they say "You pick", explore the highest-ranked open area and record the pick as a named assumption.

## Explore one level at a time

For a goal, investigate possible designs. For a design, examine what each option costs to build. Use `best-practices` for a tool or setup choice only at the implementation level. Otherwise repeat the research at the next level.

Stop and say why when the user chooses "Enough", a round uncovers nothing new or the remaining questions are cheaper to answer while building. Otherwise show the updated findings in the same format. Add new questions to the numbered list, retain unchosen areas and rerank. Ask where to explore next.

## Hand off

- **Map** — Explored areas with what each exploration settled. Unexplored areas, each with the usual practice as its default. Named assumptions, with every open point you resolved by guessing as its own bullet. Sources, so the user can dig deeper.
- **Prompt draft** — Write a prompt the user can send. Incorporate what was settled and list open questions with their defaults.
- **Next steps** — Offer to stress-test decisions with `grilling`, get recommendations through `best-practices` or enter plan mode. Leave those steps to the user to request.

Check that every explored area appears in the map or the draft.
