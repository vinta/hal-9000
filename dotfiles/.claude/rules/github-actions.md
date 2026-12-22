---
paths:
  - ".github/workflows/*.yml"
  - ".github/workflows/*.yaml"
---

# GitHub Actions

- Pin every third-party action to a full 40-char commit SHA with the version tag in a trailing comment. Tag pinning is acceptable only for first-party `actions/*` and `github/*`:

  ```yaml
  uses: owner/action@692973e3d937129bcbf40652eb9f2f61becf3332 # v4.1.7
  ```

- Verify the SHA comes from the action's upstream repo, not a fork, before pinning.
- Declare top-level `permissions: contents: read` explicitly; override per job only where required.
- Prefer a typed action input (`with: title: ${{ ... }}`) over a shell command for untrusted context; typed inputs receive values as arguments, bypassing shell expansion.
- `pull_request_target` and `workflow_run` run with write access and secrets. Never combine either with `actions/checkout` of `github.event.pull_request.head.sha`, a fork ref, or any other untrusted code. Use `pull_request` for anything that executes fork code.
- Set `persist-credentials: false` on `actions/checkout` unless the job pushes back to the repo. The default `true` stores the token in git config, readable by any subsequent step.
- Set `timeout-minutes: 10` on every job; the default is 360.
- PR-triggered workflows include a `concurrency:` group keyed on ref with `cancel-in-progress: true`.
- Set `fail-fast: false` on a matrix only when every combination's result matters.
- Renaming a workflow file is safe: the Actions sidebar lists only workflows whose file exists on the default branch, so the old entry disappears once the rename merges, and its old runs stay reachable by `gh run list --workflow <old>.yml`. Never propose deleting old runs to clear it. Required status checks in rulesets are job names, not workflow names, so they survive the rename too.
