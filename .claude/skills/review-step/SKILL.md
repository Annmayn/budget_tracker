---
name: review-step
description: Review a step's code against its step file and the repo, backend and frontend conventions.
argument-hint: "[step-file]"
disable-model-invocation: true
---

# Review a step

Step file: $ARGUMENTS

Read `.claude/skills/feature-orchestrator/SKILL.md` first. It defines the session rules, how to choose the step when none was passed, the step status, the ClickUp sync, the size limits and the conventions.

This command reports. Do not change code until the user says which findings to fix. The only file it writes before that is the step file, for its status and "Progress". The ClickUp sync still applies.

Set the status to `reviewing` before starting. If it already was, read the findings under "Progress" and check which are still open.

1. **Get the changes.** Review everything this branch changes, committed or not: `git diff --merge-base main` plus the untracked files from `git status`. Earlier steps on the branch are part of the review, but their work is not extra scope for this step: use their step and notes files to tell them apart. If there are no changes, say so and stop.
2. **Read** the step file, the conventions for each side touched, and each changed file in full, not only the diff. Judge the code as it is. Deviations recorded under "Progress" explain a choice, but do not make it right.
3. **Review against:**
   - **The step:** everything in it is built, nothing extra is, and every "Done when" item is met.
   - **The conventions:** go through each relevant `CLAUDE.md` rule by rule. Look at the surrounding code too, for existing helpers and patterns that should have been used.
   - **Correctness:** bugs, missed edge cases, security problems, and tests that would still pass if the code were broken.
4. **Run** the checks and the step-size script. Run the formatter in check mode, such as `uv run ruff format --check .`, so it does not rewrite files.
5. **Verify each finding** against the code before reporting it. Leave out personal taste and anything no rule or real failure supports.

## Report

List findings, most serious first:

- **Must fix:** bugs, broken conventions, missing or extra scope, failing checks, a size limit exceeded.
- **Consider:** real but minor improvements.

Each finding gives `file:line`, what is wrong, the rule it breaks or how it fails, and the fix. Use the final summary from the shared rules, with the findings under "Needs your review", one short bullet each, and the check results and size under "Good to know". If there are no findings, say so plainly.

Record the findings under "Progress" before asking which to fix, so they survive the session. After fixing, rerun the checks and the step-size script, and review the fixes. Then record what happened to each finding: fixed, or accepted and why.

Once nothing in "Must fix" is left, set the status to `reviewed`. Next, in a new session, is `/finish-step <step-file>`. Otherwise leave it as `reviewing`.
