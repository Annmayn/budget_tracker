---
name: feature-orchestrator
description: Shared rules for building a feature in small steps with /plan-feature, /implement-step, /finish-step and /review-step, or all at once with /e2e-feature. Use when the user asks where a feature stands, which step is next, or how the step workflow works.
---

# Feature orchestrator

A plan is split into small steps. Each step goes through the same cycle, one step at a time:

`/plan-feature` once, then for each step: `/implement-step` → `/finish-step` → `/review-step` → commit → merge into `main`

The review comes last, so it covers the code and the notes, and it closes the step.

Each step has its own branch off `main`, created by `/implement-step`.

The user starts each command, each in a new session. Finish the current one, name the next, and stop.

`/e2e-feature` is the exception: it runs the whole cycle in one session, with each step's branch stacked on the previous one, and opens one pull request per step. Its skill file lists which of these rules it changes.

If this skill is invoked on its own, list the features in `.plans/`, show the status of each step and of the linked ClickUp task, and name the next command to run. Point out a ClickUp status that does not match the steps. Change nothing.

## Sessions

- **Start:** if this conversation already ran another workflow command, or the same one for another step, stop before doing anything else. Ask the user to run `/clear` and then the command again. Continue here only if they say to.
- **During:** the next command sees only the files and git, not this conversation. Record anything it needs in the step's "Progress" section.
- **End:** update the step's status, sync ClickUp, then give the final summary.

## Final summary

Every command ends with a summary in this shape, also when it stops early:

```markdown
**Changed**
- <what is different now, and where>

**Needs your review**
- <decisions, deviations, open findings, failed checks or unmet "Done when" items>

**Good to know**
- <check results, size, ClickUp status, anything else the user may need>

**Next:** `/clear`, then `<next command with its step file>`
```

- Use short bullets, one point each, most important first. No paragraphs, and no retelling of how the work was done.
- Leave out a section that has nothing in it, except "Needs your review": write "Nothing" there.
- Never drop a failure, a deviation or a skipped check to keep it short. Group what passed into one bullet.
- Point to the step or notes file for detail instead of repeating it.
- If something must happen before the next command, such as a commit, a merge or an answer from the user, say so under "Next".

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
- **A step is finished only when its status is `finished`,** which only `/review-step` sets. A notes file alone is not enough: `/finish-step` writes it before the review. If a step is `finished` but has no notes file, tell the user and ask before going on.
- The next step is the lowest-numbered step that is not `finished`.
- `.plans/` is gitignored, so these files never count towards a step's size and are never committed.

## Progress

Each step file has a `Status:` line under its title and a "Progress" section at the end. Update the status when a command starts and again when it ends, not only at the end, so an interrupted session shows where it stopped.

| Status | Meaning | Set by | Next command |
|---|---|---|---|
| `planned` | Not started | `/plan-feature` | `/implement-step` |
| `implementing` | Code is being written | `/implement-step`, at the start | `/implement-step`, to continue |
| `implemented` | Built, checks run, not reviewed | `/implement-step`, at the end | `/finish-step` |
| `documented` | Notes file written, not reviewed | `/finish-step` | `/review-step` |
| `reviewing` | Review started, or "Must fix" findings are open | `/review-step`, at the start | `/review-step`, to continue |
| `finished` | Reviewed, no "Must fix" findings are open | `/review-step`, at the end | the next step, after commit and merge |

- If the status does not fit the command being run, such as `/review-step` on a `planned` step, say so and ask before going on.
- If a step file has no `Status:` line, work out the status from the notes file, "Progress" and git, confirm it with the user, and add it.
- Under "Progress", add short dated entries: deviations with their reasons, review findings and what was decided about each, and where to resume if the work stopped early. Add to earlier entries instead of rewriting them.
- After planning, commands change only the status and "Progress" in a step file. The rest stays as the record of what was planned, unless the user approves a change to the plan.

## ClickUp

A feature can be linked to one ClickUp task, by a line under the title of its `plan.md`. `/plan-feature` writes it:

```
ClickUp: [<task name>](<task url>)
```

`ClickUp: none` means the user chose not to link one. If the line is missing, treat it as `none` and mention it once in the report. Steps have no tasks of their own.

Each time a command changes a step's status, work out the task's status from all of the feature's steps:

| Steps | ClickUp status |
|---|---|
| All `planned` | `to do` |
| Any started, but not all `finished` | `in progress` |
| All `finished` | `complete` |

1. Read the task with the ClickUp tools (load them with ToolSearch if needed), including its available statuses. If it already has the right status, do nothing.
2. If the task's list has no status with that name, ask the user which one to use.
3. If the update would move the task backwards, such as from `complete` to `in progress`, someone may have changed it by hand. Ask first.
4. Otherwise update it without asking, and say so in the report.

- The step files are the source of truth. Never change a step's status to match ClickUp.
- Change only the task's status. Leave its description, comments, subtasks and other fields alone.
- If ClickUp cannot be reached, carry on with the command and report that the sync did not happen. The next sync corrects it, because the status always comes from the step files.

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
