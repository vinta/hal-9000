#!/usr/bin/env python3
"""Check a Claude Code memory directory: one MEMORY.md entry per topic file, no entry to a missing file, every [[link]] naming a memory's name: slug."""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path

ENTRY = re.compile(r"\]\(([^)\s]+\.md)\)")
LINK = re.compile(r"\[\[([^\]]+)\]\]")
NAME = re.compile(r"^name:\s*(.+?)\s*$", re.MULTILINE)


def frontmatter(text: str) -> str:
    parts = text.split("---\n", 2)
    return parts[1] if text.startswith("---\n") and len(parts) == 3 else ""  # noqa: PLR2004 magic-value-comparison


def problems(memory_dir: Path) -> list[str]:
    index = memory_dir / "MEMORY.md"
    if not index.exists():
        return [f"{index} does not exist"]
    entries = Counter(ENTRY.findall(index.read_text(encoding="utf-8")))
    topics = {p.name: p.read_text(encoding="utf-8") for p in sorted(memory_dir.glob("*.md")) if p.name != "MEMORY.md"}
    slugs = {m.group(1).strip("\"'") for text in topics.values() for m in [NAME.search(frontmatter(text))] if m}
    found = [f"MEMORY.md links {target}, which does not exist" for target in sorted(entries) if target not in topics]
    found += [f"{name} has no MEMORY.md entry" for name in topics if name not in entries]
    found += [f"{name} has {entries[name]} MEMORY.md entries; keep one" for name in topics if entries[name] > 1]
    for name, text in topics.items():
        for link in LINK.findall(text):
            if link not in slugs:
                kind = "a filename, not a name: slug" if link.endswith(".md") else "no memory carries that name: slug"
                found.append(f"[[{link}]] in {name}: {kind}")
    return found


if __name__ == "__main__":
    if len(sys.argv) != 2:  # noqa: PLR2004 magic-value-comparison
        sys.exit("usage: check_index.py <memory-dir>")
    found = problems(Path(sys.argv[1]))
    print("\n".join(found))
    sys.exit(1 if found else 0)
