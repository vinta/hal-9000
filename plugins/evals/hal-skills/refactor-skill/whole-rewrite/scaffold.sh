#!/usr/bin/env bash
set -euo pipefail
mkdir -p skills/incident-notes
cat > skills/incident-notes/SKILL.md <<'X'
---
name: incident-notes
description: Use when the user asks to write up an incident or outage ("write the postmortem", "summarize last night's outage") after it is resolved. Builds a timeline from the alert channel and the deploy log, one line per event in UTC, names the trigger and the fix in a sentence each, and lists follow-ups with their owners, so the team can read later what happened and who does what next. Not for live incident response
---

# Incident Notes

This skill helps you write incident notes. Incident notes matter because the team reads them later.

## Workflow

### 1. Gather

Read the alert channel export and the deploy log for the incident window. Take times from the deploy log when the two disagree, since alert timestamps lag by up to two minutes.

### 2. Timeline

Write the timeline as one line per event, oldest first, each starting with the UTC time. Every line in the timeline should start with the time in UTC.

### 3. Cause and fix

Name the trigger and the fix in one sentence each. When the trigger is still unknown, write "Trigger: unknown" instead of guessing, since a guessed cause gets copied into the follow-ups.

### 4. Follow-ups

List follow-ups as checkboxes, each with one owner. A follow-up with no owner goes under "Unowned", since nobody picks up an unassigned item.

## Constraints

- Use UTC times in the timeline.
- Do not guess the trigger: write "Trigger: unknown".
- Every follow-up has one owner or goes under "Unowned".
- Prefer the deploy log's times over the alert channel's.
X
