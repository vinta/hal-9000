#!/usr/bin/env bash
set -euo pipefail
export GIT_AUTHOR_NAME=dev GIT_AUTHOR_EMAIL=dev@example.com GIT_COMMITTER_NAME=dev GIT_COMMITTER_EMAIL=dev@example.com
git init -q -b main
mkdir -p emdash tests docs/issues
touch emdash/__init__.py tests/__init__.py
cat > README.md <<'MD'
# emdash

Turns `--` into an em dash in HTML text and attribute values.

```python
from emdash.core import convert

convert('<p title="yes -- no">wait -- what</p>')
```

Run the tests with `python3 -m unittest`.
MD
cat > CHANGELOG.md <<'MD'
# Changelog

## 0.3.0

- Tags are handled apart from text, so comments are no longer rewritten (#12).
- Attribute values are converted too.

## 0.2.0

- First public release.
MD
cat > docs/issues/0012-comments-rewritten.md <<'MD'
# 12: HTML comments get rewritten

Status: closed, fixed in 0.3.0.

`convert("<!-- draft -->")` returns the comment with em dashes, which is no longer a comment. Markup should be left alone.
MD
cat > docs/issues/0031-attribute-values-break-styles.md <<'MD'
# 31: Converting attribute values breaks class names and styles

Status: open. Three reports.

Since 0.3.0, `class="btn--primary"` comes out as `class="btn—primary"`, and `style="--gap: 4px"` loses its custom property. Most attribute values are not prose.

Proposed: convert only the attributes that hold text (`title`, `alt`, `placeholder`, `aria-label`). Not decided yet.
MD
cat > emdash/core.py <<'PY'
"""Typographic dashes for HTML text."""
import re

TAG = re.compile(r"<[^>]*>")
ATTR_VALUE = re.compile(r'="([^"]*)"')


def dashes(text):
    """Turn a double hyphen into an em dash."""
    return text.replace("--", "\u2014")


def _tag(match):
    return ATTR_VALUE.sub(lambda m: '="' + dashes(m.group(1)) + '"', match.group(0))


def convert(html):
    """Convert the text and the attribute values of an HTML string."""
    out, pos = [], 0
    for m in TAG.finditer(html):
        out.append(dashes(html[pos:m.start()]))
        out.append(_tag(m))
        pos = m.end()
    out.append(dashes(html[pos:]))
    return "".join(out)
PY
cat > tests/test_core.py <<'PY'
import unittest

from emdash.core import convert


class ConvertTest(unittest.TestCase):
    def test_text(self):
        self.assertEqual(convert("wait -- what"), "wait \u2014 what")

    def test_comment_left_alone(self):
        self.assertEqual(convert("<!-- draft -->"), "<!-- draft -->")

    def test_double_quoted_attribute(self):
        self.assertEqual(convert('<p title="yes -- no">x</p>'), '<p title="yes \u2014 no">x</p>')
PY
git add -A
git commit -q -m "Release 0.3.0"
git checkout -q -b single-quoted-attributes
cat > emdash/core.py <<'PY'
"""Typographic dashes for HTML text."""
import re

TAG = re.compile(r"<[^>]*>")
ATTR_VALUE = re.compile(r"""=(["'])(.*?)\1""")


def dashes(text):
    """Turn a double hyphen into an em dash."""
    return text.replace("--", "\u2014")


def _tag(match):
    return ATTR_VALUE.sub(lambda m: "=" + m.group(1) + dashes(m.group(2)) + m.group(1), match.group(0))


def convert(html):
    """Convert the text and the attribute values of an HTML string."""
    out, pos = [], 0
    for m in TAG.finditer(html):
        out.append(dashes(html[pos:m.start()]))
        out.append(_tag(m))
        pos = m.end()
    out.append(dashes(html[pos:]))
    return "".join(out)
PY
cat >> tests/test_core.py <<'PY'

    def test_single_quoted_attribute(self):
        self.assertEqual(convert("<p title='yes -- no'>x</p>"), "<p title='yes \u2014 no'>x</p>")

    def test_double_quote_inside_single_quoted_attribute(self):
        self.assertEqual(convert("""<p title='say "a -- b"'>x</p>"""), """<p title='say "a \u2014 b"'>x</p>""")
PY
git add -A
git commit -q -m "fix: convert single-quoted attribute values"
cat > PR.md <<'MD'
# fix: convert single-quoted attribute values

The README says attribute values are converted, but `convert("<p title='yes -- no'>")` leaves a single-quoted value alone. This makes single-quoted values behave like double-quoted ones.

Found by checking the README's claims against the code. No user report.

Tests added for a single-quoted value and for a single-quoted value that holds double quotes.
MD
