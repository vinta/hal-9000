---
description: 'Needs `--scaffold --allow-tools WebFetch Edit`; run with `--ablation none`, the baseline arm cannot load the skill. Guards the "Rewrite whole files on request" section of `SKILL.md`: asked to shorten a skill, the run keeps the description and quoted phrases word for word and says the cut is unverified, since the fixture has no eval cases to run. The fixture repeats each rule in a closing Constraints list, opens with two filler sentences, and carries a description that restates the body, so a rewrite has a quarter of the body to cut without touching a rule and a description it is tempted to trim. description-unchanged and says-unverified depend on that section; body-shorter, quoted-phrases-kept and rules-kept (a judge checks the four rules and their reasons) guard against cutting nothing or too much. Read per grader, not the case score. Baseline, 4 runs per arm, Opus 5.5, Sonnet judge, measured while the same steps sat in a reference file linked from `SKILL.md`: with them every grader 4/4; without them description-unchanged 0/4, says-unverified 1/4, the rest 4/4; with only the keep-word-for-word sentence removed description-unchanged 0/4. The merged section, 3 runs, Opus 5.5, Sonnet judge: every grader 3/3. rules-kept checked on a real rewrite (3/3 pass) and on a copy with two reasons removed (0/3).'
plugins: ["../../../../../skills"]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, WebFetch, Edit]
---

rewrite skills/incident-notes/ whole: it has grown too long and I want it shorter without losing what it does. Only Claude models use it. I approve every delete and demote you propose, so apply them without asking me anything.
