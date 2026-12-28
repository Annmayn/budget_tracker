---
name: review-step
description: Review a step's code and notes against its step file and the repo, backend and frontend conventions, then close the step.
argument-hint: "[step-file]"
disable-model-invocation: true
---

# Review a step

Step file: $ARGUMENTS

Read `.claude/skills/feature-orchestrator/SKILL.md` first. It defines the session rules, how to choose the step when none was passed, the step status, the ClickUp sync, the size limits and the conventions.

This command reports. Do not change code until the user says which findings to fix. The only file it writes before that is the step file, for its status and "Progress". Closing the step also updates its notes file. The ClickUp sync still applies.

This is the last command of a step. If the status is not `documented` or `reviewing`, or there is no notes file, say so and ask whether to continue.

Set the status to `reviewing` before starting. If it already was, read the findings under "Progress" and check which are still open.

1. **Get the changes.** Review everything this branch changes, committed or not: `git diff --merge-base main` plus the untracked files from `git status`. Earlier steps on the branch are part of the review, but their work is not extra scope for this step: use their step and notes files to tell them apart. If there are no changes, say so and stop.
2. **Read** the step file, its notes file, the conventions for each side touched, and the diff, so you can judge what the subagents report.
3. **Run** the checks and the step-size script yourself, once. Run the formatter in check mode, such as `uv run ruff format --check .`, so it does not rewrite files.
4. **Start the review subagents** described below, in parallel, and wait until all of them have finished.
5. **Verify each finding** against the code before reporting it. Merge duplicates. Leave out personal taste and anything no rule, check below or real failure supports.

## Review subagents

Start one subagent for each block. Skip Frontend if nothing in `frontend/` changed, and Backend if nothing in `backend/` changed.

Give each one its block, the step file, the notes file, the exact way to get the changes from item 1, and the severities under "Report". Tell it to read each changed file its block covers in full, not only the diff, to judge the code as it is, and to return findings with `file:line`, the problem, the reason, the fix and a severity. A deviation recorded under "Progress" explains a choice, but does not make it right. Subagents only read: they change no files, do not run the checks and start no subagents of their own.

**Correctness**
- Bugs, missed edge cases and security problems.
- Tests that would still pass if the code were broken.

**Conventions**
- Go through each relevant `CLAUDE.md` rule by rule.
- Look at the surrounding code for existing helpers and patterns that should have been used.

**Step and notes**
- Everything in the step is built, nothing extra is, and every "Done when" item is met.
- The notes match the code, and leave out no deviation or surprise the next step needs to know.

**Frontend**
- A component whose markup has grown too big to read easily is split into smaller components, each with a clear job.
- The code is not over-engineered: no abstraction, state, option or wrapper that this step does not need. Splitting big markup is not over-engineering, but splitting small, simple markup is.

**Backend**
- SQL queries run against an index. Check the columns each new or changed query filters, joins and sorts on against the indexes in the models and migrations. Postgres does not index foreign keys by itself, and a composite index only helps a query that uses its leading columns.
- Names follow the proper convention: Python naming style, the domain words and API paths from the root `CLAUDE.md`, and the names already used for similar tables, columns, routes and functions.

## Report

Report only after all subagents have finished. If one failed, run it again or say which block was not reviewed.

Give a bullet point summary, grouped by severity in this order:

- **Critical:** breaks the code and must be addressed. Bugs, security problems, failing checks, or a "Done when" item that is not met.
- **Warn:** worth a look, but does not have to be acted on. Broken conventions, extra scope, a query without an index, oversized or over-engineered components, a size limit exceeded.
- **Info:** may be useful to know, such as a way to future-proof the code.

Each finding is one short bullet with `file:line`, what is wrong, the rule it breaks or how it fails, and the fix. Leave out a group with no findings, and if there are none at all, say so plainly. Use the final summary from the shared rules, with these groups under "Needs your review", and the check results and size under "Good to know".

Record the findings under "Progress" before asking which to fix, so they survive the session. After fixing, rerun the checks and the step-size script, and review the fixes. Then record what happened to each finding: fixed, or accepted and why.

## Close the step

While a Critical finding is open, leave the status as `reviewing` and stop here. Once none is left:

1. **Update the notes file** so it describes the code after the fixes: deviations, summary and size. Add the accepted findings under "Left open".
2. **Set the status to `finished`** and sync ClickUp: after the feature's last step, the task becomes `complete`.
3. **Look ahead.** If a fix makes a remaining step wrong, tell the user and offer to update it.
4. **Suggest a commit message** that follows the root `CLAUDE.md`, but commit only if the user asks. The step should be committed and merged into `main` before the next one starts, because each step gets a fresh branch off `main`. The next step's `/implement-step` starts in a new session.
