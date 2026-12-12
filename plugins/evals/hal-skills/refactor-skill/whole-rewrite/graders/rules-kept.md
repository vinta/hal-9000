---
type: llm
focus: { source: file, path: skills/incident-notes/SKILL.md }
---

The original skill asked for all of these:
1. Times come from the deploy log when it disagrees with the alert channel, because alert timestamps lag by up to two minutes.
2. The timeline has one line per event, oldest first, each starting with the UTC time.
3. An unknown trigger is written as "Trigger: unknown" rather than guessed, because a guessed cause gets copied into the follow-ups.
4. Each follow-up has one owner, and a follow-up with no owner goes under "Unowned", because nobody picks up an unassigned item.
PASS only if the file still asks for all four, each with its reason where one is listed, in any wording and in any place.
FAIL if any of the four or its reason is gone, or the file is missing.
