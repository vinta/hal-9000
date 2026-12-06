#!/usr/bin/env python3
"""Check a commit message against the commit skill's format; prints one line per problem and exits 1 when there is any."""

from __future__ import annotations

import re
import sys

TYPES = ("build", "chore", "ci", "docs", "feat", "fix", "perf", "refactor", "revert", "style", "test")
FOOTERS = (
    "Co-Authored-By: Claude <noreply@anthropic.com>",
    "Co-Authored-By: Codex <noreply@openai.com>",
    "Co-Authored-By: Gemini <gemini-code-assistant@google.com>",
)
SUBJECT_LIMIT = 72


def problems(message: str) -> list[str]:
    lines = message.strip().splitlines()
    if not lines:
        return ["the message is empty"]
    subject, rest = lines[0], lines[1:]
    found = []
    if not re.match(rf"({'|'.join(TYPES)}): \S", subject):
        found.append(f"subject must start with one of {', '.join(t + ':' for t in TYPES)} and no scope: {subject!r}")
    if len(subject) > SUBJECT_LIMIT:
        found.append(f"subject is {len(subject)} chars; keep it at {SUBJECT_LIMIT} or fewer")
    footers = [line for line in rest if line.lower().startswith("co-authored-by:")]
    if footers:
        if len(footers) > 1 or rest[-1] != footers[0]:
            found.append("put exactly one Co-Authored-By footer, on the last line")
        if footers[-1] not in FOOTERS:
            found.append(f"footer {footers[-1]!r} is not one of: {'; '.join(FOOTERS)}")
        rest = [line for line in rest if line not in footers]
    if len([line for line in rest if line.strip()]) > 1:
        found.append("the body is more than one line; write it as one or two sentences on one line")
    return found


if __name__ == "__main__":
    if len(sys.argv) != 2:  # noqa: PLR2004 magic-value-comparison
        sys.exit('usage: check_message.py "<message>"')
    found = problems(sys.argv[1])
    print("\n".join(found))
    sys.exit(1 if found else 0)
