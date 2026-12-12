# Rewrite a skill whole

An audit's verdicts leave a skill's structure and wording in place, so shortening it takes a whole-file rewrite. Start once the audit's decisions are settled.

1. **Baseline.** When the skill has eval cases, run them on the unedited skill, at least three runs per case, and keep the result of each case. Use `claude plugin eval` in Claude Code or the `skill-creator` skill's forward-testing in Codex.
2. **Rewrite each file whole.** List every behavior the file asks for, with its conditions, exceptions, reasons and quoted phrases. Then write the shortest file that asks for the same list: one home per behavior, sections in the order a run meets them and no closing list that restates earlier steps. Keep the description and every phrase in quotation marks word for word unless the user asked to change them, since triggering depends on that wording.
3. **Rerun.** Run the same cases on the rewrite and compare case by case. A gap no larger than the spread between the baseline's own runs is no result. When a case drops, restore the dropped text it exercises and rerun that case.
4. **Report.** Give each file's word count before and after, what the rewrite dropped, grouped by kind, and the result of each case. When the skill has no eval cases or they could not run, say the cut is unverified and name, for each dropped group, a prompt that would exercise it.
