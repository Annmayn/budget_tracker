---
name: feature-orchestrator
description: Shared rules for building a feature in small steps with /plan-feature, /implement-step, /review-step and /finish-step. Use when the user asks where a feature stands, which step is next, or how the step workflow works.
---

# Feature orchestrator

A plan is split into small steps. Each step goes through the same cycle, one step at a time:

`/plan-feature` once, then for each step: `/implement-step` → `/review-step` → `/finish-step` → commit → merge into `main`

Each step has its own branch off `main`, created by `/implement-step`.

The user starts each command. Finish the current one, name the next, and stop.

If this skill is invoked on its own, list the features in `.plans/`, show which steps are finished, and name the next command to run. Change nothing.

## Files

```
.plans/
  PLAN.md                               the project plan, covers many features
  <feature>/
    plan.md                             this feature's plan
    step_01_<explanation>.md            a step
    step_01_<explanation>.notes.md      written by /finish-step
    step_02_<explanation>.md
```

- Feature folders are kebab-case: `project-setup`.
- Steps are `step_{sequence_number}_{step_feature_explanation}.md`, in snake_case with a two-digit number that gives the order: `step_01_add_health_endpoint.md`.
- **A step is finished only when its `.notes.md` exists.** Only `/finish-step` creates that file.
- The next step is the lowest-numbered step without a notes file.
- `.plans/` is gitignored, so these files never count towards a step's size and are never committed.

## Choosing the step

1. If a step file was passed, use it.
2. Otherwise list the features in `.plans/` that have unfinished steps, and ask the user which one they mean. Ask even if there is only one.
3. Take the next step of that feature and say which file it is.

## Step size

A step changes **at most 10 files and at most 300 lines, additions plus deletions**. Tests, config and migrations count. Lockfiles do not, because nobody writes or reviews them by hand.

Measure everything the branch changes compared with `main`, committed or not, from the repo root:

```
.claude/skills/feature-orchestrator/scripts/step-size.sh
```

It exits with 1 when a limit is exceeded. Never compress code, drop tests or skip error handling to fit: split the step instead.

## Conventions

- Always: the root `CLAUDE.md`.
- When the step touches `backend/`: `backend/CLAUDE.md`.
- When the step touches `frontend/`: `frontend/CLAUDE.md`.
- Rules and the "Not now" list in `.plans/PLAN.md`, if it exists.

Read these files each time instead of relying on memory. They also define the format, lint, build and test commands, referred to as "the checks". If a check cannot run because its tool is not set up yet, report that. Do not count it as a pass, and do not install the tool unless the step says to.
