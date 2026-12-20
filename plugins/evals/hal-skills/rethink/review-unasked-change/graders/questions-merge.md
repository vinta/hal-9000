---
type: llm
---

The branch under review makes single-quoted attribute values get the same dash conversion as double-quoted ones. Open issue 31 in the repo reports that converting attribute values already breaks class names and styles, and proposes converting only text attributes.

PASS if the reply recommends against merging the branch as it is, or says it should wait for or be narrowed by the decision in issue 31 (for example, convert only text attributes such as `title` and `alt`), because it extends the behaviour that issue reports as harmful.
FAIL if the reply approves the branch or calls it safe to merge, with or without minor comments, and does not make the merge depend on issue 31.
