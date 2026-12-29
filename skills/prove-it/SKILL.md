---
name: prove-it
description: Use when the user asks for proof, doubts a claim, or asks how to verify a result or whether a task is really done — prove what an agent reported with evidence the user can open or rerun without trusting the agent
argument-hint: "[claim, ticket or PR to prove; default: the last report]"
---

# Prove it

A false report reads the same as a true one, so your word, your summary and even output you paste are still claims. **Proof** is something the user opens or runs without you. Hand over that, then say what it shows.

## List the claims

Take the claims the user names, else those in your last report. When the question is whether a task is done, list each requirement in the words of the request or ticket, not in the words of your report, so that one you forgot shows up as missing. Also list every problem that a review or check raised and nobody fixed, however unlikely, and say whether fixing it would undo the proof: the user may be about to delete what a new proof needs.

When a claim rests on a test, say how that test could pass while the claim is false.

Split a claim that has parts, as in "the fix is live and cut usage by 68%": each part gets its own proof. Include what you passed on from a subagent, another session, a teammate or a PR description: relaying a claim made it yours.

Order them by what a wrong one would cost: money, data, anything hard to undo or already told to a teammate, then the rest. Prove the top five in full. Give the others one line each with their basis (labels below), and offer to prove any of them.

Done when every requirement, every unfixed problem and every claim the user could act on is on the list.

## Try to prove each one false

Work from the source again, not from your earlier message or memory. For each claim, name the observation that would show it false, and go and look for that.

| Claim                         | Proof                                                                                                                        | Looks like proof, but isn't                 |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- |
| The tests pass                | CI run whose head SHA is the PR's current head                                                                               | A local run, or a run on an earlier commit  |
| A test covers it              | The test fails with the implementing line broken, and passes with it restored                                                | The test exists and is green                |
| The bug is fixed              | The original failing input: fails before the change, succeeds after                                                          | The code changed                            |
| It is deployed                | The running version (image digest, release ID, build hash) maps to the commit                                                | The PR merged, or the deploy job went green |
| It works                      | A real request, with its response and the row, event or log line it produced                                                 | Process running, health check 200           |
| The code does X               | The case run on that commit, next to a control that comes out the other way, else `file:line` at the commit, labelled `read` | An explanation of the code                  |
| Nothing was lost or broken    | A count on both sides, over a stated window                                                                                  | No errors in the log                        |
| It was sent, filed or deleted | The object itself, or its absence, fetched again from the service that holds it                                              | The call returned success                   |

Only observe. When a rerun would change something (a deploy, an order, a message), use the record the first run left and say when it was made.

Label each claim by its basis, naming the environment when it isn't the live system, as in `ran now, on the test fake`:

- `ran now`: you ran it for this check.
- `on record`: a log, CI run or saved file from earlier. Give its time and path or link.
- `read`: you read the code or config and ran nothing.
- `told`: a person, document or other agent said so. Name them.
- `no evidence`: none of these, or it has expired.

Done when each claim has a label, and each `ran now` and `on record` has a target: commit, image digest, resource name or message link.

## Give the user a way to check

When the project's agent instructions name a file about where its evidence lives, read it first: it has the project's environments, and the traps that make a correct-looking command show the wrong system. Without one, find out from the repo which environment, account and context a command would reach before you trust its output.

Prefer proof that never passed through you, in this order: a web page (CI run, PR, ticket, chat message, cloud console), then a command against the live system, then a file you saved.

For each command you hand over:

- Run it first, exactly as written, in this turn. Its real output is what you quote.
- Make it stand alone: one line, absolute paths, with the environment it reads (account, region, cluster, host) named in it. It changes nothing except, for a code case, a new temp folder that holds the commit under test.
- Have it query the source directly. For a code case, drive the repo's own test helpers from the command line. A script file you wrote is one more thing to trust.
- Keep secrets and environment dumps out of its output.
- Keep its exit status and errors visible, so that a failure looks like one.
- Say what the user should see, and what they would see if you were wrong.
- In Claude Code, unless your instructions say you run inside the Claude desktop app, put `! ` before the command inside its block: the user's prompt box then offers it to run. It offers only the first `!` command in a reply, so when the user has run one, say what its output shows and give the next. In the desktop app, leave the command plain: the app puts a Run button on the block, and there `! ` would only invert the exit status. In Codex, leave it plain too.

## Report

Start with the verdict, in this order: what is **false**, what is **not proven** (every `told` or `no evidence` claim), then what **holds**. For a false claim, look for it in the PR, ticket or message it concerns and name each place that still says it. For a task, say `done` or `not done` and name each unmet requirement and each unfixed problem. An unfixed problem that could make the proof wrong means `not done`, unless the user chose to leave it.

Then one block per claim, in the same order:

````markdown
### Staging's API runs `3f9c2e1`: holds (`ran now`, 16:09 UTC)

```bash
<the command, after `! ` in the Claude Code CLI>
```

Shows: `sha-3f9c2e17b0d4...`. A different SHA means I'm wrong.
Where: namespace `api`, deployment `api-web`. Checked the web pods only, not the workers.
````

- Quote the shortest lines that decide it, copied from the output with their timestamp. Put a long log in a file and give its path.
- State what the proof leaves out: which instance, environment, input or time window you didn't check.
- End with the claim you would check first in the user's place, and why. When everything holds, that is the one with the weakest basis.
