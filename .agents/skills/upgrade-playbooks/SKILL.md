---
name: upgrade-playbooks
description: (project) Use when upgrading install tasks in playbooks/roles/ against upstream docs — bumping a pinned version, adopting a newly recommended install method, repointing a doc link that moved, or realigning the community.general pin with the brew-installed ansible and CI's ansible-lint action with uv.lock
user-invocable: true
model: sonnet
effort: high
metadata:
  internal: true
---

# Update Playbooks

Close the **drift** between each install task in `playbooks/roles/*/tasks/main.yml` and the upstream docs it cites, then commit per tool.

Drift takes three forms, and all three are checked against the same source — the `#` comment URL above the task:

- **Version drift**: The pin trails the newest release of its **release line**.
- **Method drift**: Upstream now recommends a different way to install.
- **Link drift**: The doc URL itself moved.

A **release line** is the version prefix a project treats as a stable series: the major for Node, the major and minor for Python and kubectl. The current pin sets the line, and every bump stays inside it. When a newer line exists, keep the pin on its current line and report the newer line in the final summary so the user can decide.

## Scan

```bash
grep -rn -E '^# https?://|^- name:' playbooks/roles/*/tasks/main.yml
```

Each URL documents the next task below it. Leave out a task with no URL: it has no source to check against. Done when every install task with a URL is listed with its role, its doc URL, and any version pinned in its name, command body, or download URL.

## Read the upstream docs

Take all three answers from each doc URL, fetching its page once:

- **Newest tag inside the release line**: `gh api repos/OWNER/REPO/releases --jq '.[].tag_name'` for a `github.com/OWNER/REPO` link, WebFetch otherwise.
- **The install commands the page currently recommends for macOS**: Quote them verbatim, including which method the page calls recommended when it ranks them.
- **Where the URL lands**: `curl -sIL -o /dev/null -w '%{http_code} %{url_effective}\n' URL`.

Done when every task has today's version, install commands, and final URL, each from a fetch made in this run. Anything recalled from training data is stale by definition.

## Edit

Apply version and link drift, matching the surrounding task style:

- **Version**: Replace the old version at every occurrence in the role: the task `name:`, each command line, and any URL. Done when grepping the file for the old version returns nothing.
- **Link**: Repoint the `#` comment at the URL that resolved.

Keep each task's install method, and note each tool whose page recommends a different macOS method for Offer method switches. A page that ranks nothing recommends every method it lists, so note a tool only when its task's method is no longer among them.

## Match the collection pin to brew's ansible

`playbooks/collections/requirements.yml` pins `community.general`, the collection supplying the `homebrew`, `homebrew_tap`, and `homebrew_cask` modules the roles install through. Upstream releases do not drive this pin — the brew-installed ansible does. Locally, `ansible-playbook` and `make lint` both load the copy brew bundles; only CI, which has no brew, installs the pin. So a pin that disagrees with brew means CI validates different module code than `ansible-playbook` executes here, silently.

```bash
ansible-galaxy collection list community.general
```

When they differ, set the pin to brew's version. Never the reverse, and never to the newest release on Galaxy — a pin ahead of brew drifts from what runs here just as badly as one behind it. The comment above the pin names the brew-installed ansible's version, so update it in the same edit. Nothing else needs a change: CI installs the pin on its next run.

## Match CI's ansible-lint to uv.lock

`uv run pytest tests/playbooks/test_ansible_lint_pin.py` fails when the `ansible/ansible-lint` action in `.github/workflows/validate-playbooks.yml` differs from the version in `uv.lock`; repin as its message says. Never bump `uv.lock` instead: that is not this skill's job.

## Verify and commit

Run `make lint`. Then invoke the `commit` skill once, since a single call commits the whole working tree. Ask for one commit per tool, with a collection pin bump and an action repin each in their own commit, separate from any role. Where a change fixes something, say what was wrong, e.g. `the kubectl doc link returned 404`; a plain version bump needs no reason.

## Offer method switches

Once the commits from Verify and commit are made, ask the user with `AskUserQuestion` in Claude Code or `request_user_input` in Codex whether to switch each tool noted in Edit, one question per tool, up to four per call in Claude Code and three in Codex. Each question offers keeping the current method and switching to the page's recommended one, quoting the recommended commands in that option's `preview` where the tool has one and printing them before the question otherwise; when the switch would cost something the task has, such as a version pin Homebrew cannot hold or a script's self-update, say so in the option's description.

For each yes, adopt the upstream commands; a script install points its `creates:` guard at the binary the script produces. A Homebrew install uses the `homebrew` module at `state: latest`, which also replaces any separate upgrade task, as fnm and bun show; a formula from the project's own tap takes a `homebrew_tap` task above it. Then run `make lint` and commit the switched tools as in Verify and commit.

Close with a summary: what changed per tool, which tools were already current, which method switches the user declined, and any newer release lines waiting on the user.
