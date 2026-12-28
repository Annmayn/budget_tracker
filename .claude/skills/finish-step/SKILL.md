---
name: finish-step
description: Write a step's .notes.md file before its review, with deviations from the step and a summary for the next one.
argument-hint: "[step-file]"
disable-model-invocation: true
---

# Finish a step

Step file: $ARGUMENTS

Read `.claude/skills/feature-orchestrator/SKILL.md` first. It defines the session rules, how to choose the step when none was passed, the step status, the ClickUp sync and the file layout.

The notes describe a complete step, so write them only when it is one. `/review-step` comes after this and closes the step.

1. **Confirm the step is ready.** Run the checks and go through "Done when". Run the formatter in check mode, such as `uv run ruff format --check .`, so it does not rewrite files. If a check fails or an item is not met, stop and report it. A check that cannot run because its tool is not set up yet does not block finishing: record it under "Left open". If the status is not `implemented`, say so and ask whether to continue.
2. **Compare the step file with the real changes**, using `git diff HEAD` and the untracked files, or the step's commits if it is already committed. Take the reasons for deviations from "Progress". If a deviation has no recorded reason, ask instead of guessing.
3. **Write the notes** next to the step file: `step_01_add_models.md` gets `step_01_add_models.notes.md`. If it already exists, ask before replacing it. Then set the step's status to `documented`, and change nothing else in the step file except "Progress". Sync ClickUp.
4. **Look ahead.** Read the remaining steps. If a deviation makes one of them wrong, tell the user and offer to update it.
5. **Report** with the final summary from the shared rules: the notes path, the ClickUp status, and any affected steps. Do not commit: the review may still change the code. Next, in a new session, is `/review-step <step-file>`.

## Notes template

Keep it short. The reader is whoever implements the next step, with no memory of this one.

```markdown
# Notes: <NN>. <Step title>

Written: <YYYY-MM-DD>
Size: <n> files, +<n> -<n>

## Deviations

- **<What differs from the step file>**: <why, and what it affects>

<Or "None.">

## Summary for the next step

- <What now exists and where: files, functions, routes, components to build on>
- <Decisions, limits or surprises that are not obvious from the code>

## Left open

- <Checks that could not run, problems noticed outside the step. `/review-step` adds the findings it accepts>

<Or "Nothing.">
```
