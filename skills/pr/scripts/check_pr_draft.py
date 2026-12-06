#!/usr/bin/env python3
"""Check a PR draft (title line, blank line, body) against the pr skill's format; prints one line per problem and exits 1 when there is any."""

from __future__ import annotations

import re
import sys

TITLE_LIMIT = 72
ISSUE_LINE = re.compile(r"(Fix|Part of) (\[[^\]]+\]\(https://\S+\)|[A-Z][A-Z0-9]+-\d+)")
ISSUE_LIKE = re.compile(r"(Fix|Part of) (\[|#|https?://|[A-Z][A-Z0-9]+-\d)")


def problems(draft: str) -> list[str]:
    lines = draft.strip().splitlines()
    if not lines:
        return ["the draft is empty"]
    title = lines[0]
    found = []
    if len(title) >= TITLE_LIMIT:
        found.append(f"title is {len(title)} chars; keep it under {TITLE_LIMIT}")
    prefix = re.match(r"\w+(\([^)]*\))?!?: ", title)
    if prefix:
        found.append(f"title starts with a type prefix ({prefix.group(0).strip()}); drop it")
    if "`" in title:
        found.append("title has backticks; GitHub shows titles as plain text, so write file names bare")
    if re.match(r"(#|Title:|\*\*)", title):
        found.append("line 1 is a label or heading; it must be the title itself")
    if len(lines) > 1 and lines[1].strip():
        found.append("line 2 must be blank, between the title and the body")
    trailing = []
    for line in reversed(lines[2:]):
        if not ISSUE_LIKE.match(line):
            break
        trailing.append(line)
    found += [f"issue line {line!r} must read `Fix [<issue>](<issue URL>)` or `Fix ENG-123`" for line in trailing if not ISSUE_LINE.fullmatch(line)]
    found += [f"issue line {line!r} appears more than once" for line in sorted(set(trailing)) if trailing.count(line) > 1]
    return found


if __name__ == "__main__":
    if len(sys.argv) != 2:  # noqa: PLR2004 magic-value-comparison
        sys.exit('usage: check_pr_draft.py "<draft>"')
    found = problems(sys.argv[1])
    print("\n".join(found))
    sys.exit(1 if found else 0)
