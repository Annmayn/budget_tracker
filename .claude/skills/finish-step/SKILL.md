---
name: finish-step
description: Close a step by writing its .notes.md file, with deviations from the step and a summary for the next one.
argument-hint: "[step-file]"
disable-model-invocation: true
---

# Finish a step

Step file: $ARGUMENTS

Read `.claude/skills/feature-orchestrator/SKILL.md` first. It defines the session rules, how to choose the step when none was passed, the step status, the ClickUp sync and the file layout.

The notes file marks the step as finished, so write it only when that is true.

1. **Confirm the step is ready.** Run the checks and go through "Done when". Run the formatter in check mode, such as `uv run ruff format --check .`, so it does not rewrite files. If a check fails, an item is not met, or a "Must fix" finding is open, stop and report it. A check that cannot run because its tool is not set up yet does not block finishing: record it under "Left open". If the status is not `reviewed`, say so and ask whether to continue.
2. **Compare the step file with the real changes**, using `git diff HEAD` and the untracked files, or the step's commits if it is already committed. Take the reasons for deviations and the accepted findings from "Progress". If a deviation has no recorded reason, ask instead of guessing.
3. **Write the notes** next to the step file: `step_01_add_models.md` gets `step_01_add_models.notes.md`. If it already exists, ask before replacing it. Then set the step's status to `finished`, and change nothing else in the step file except "Progress". Sync ClickUp: after the feature's last step, the task becomes `complete`.
4. **Look ahead.** Read the remaining steps. If a deviation makes one of them wrong, tell the user and offer to update it.
5. **Report** with the final summary from the shared rules: the notes path, the ClickUp status, any affected steps and the next step. Suggest a commit message that follows the root `CLAUDE.md`, but commit only if the user asks. The step should be committed and merged into `main` before the next one starts, because each step gets a fresh branch off `main`. The next step's `/implement-step` starts in a new session.

## Notes template

Keep it short. The reader is whoever implements the next step, with no memory of this one.

```markdown
# Notes: <NN>. <Step title>

Finished: <YYYY-MM-DD>
Size: <n> files, +<n> -<n>

## Deviations

- **<What differs from the step file>**: <why, and what it affects>

<Or "None.">

## Summary for the next step

- <What now exists and where: files, functions, routes, components to build on>
- <Decisions, limits or surprises that are not obvious from the code>

## Left open

- <Accepted review findings, checks that could not run, problems noticed outside the step>

<Or "Nothing.">
```
