---
name: plan-feature
description: Break a plan file or ClickUp link into small, ordered step files of at most 10 files and 300 changed lines each.
argument-hint: "[plan-file | clickup-link] [feature or task]"
disable-model-invocation: true
---

# Plan a feature

Input: $ARGUMENTS

Read `.claude/skills/feature-orchestrator/SKILL.md` first. It defines the session rules, file layout, step status, ClickUp sync, size limits and conventions.

This command writes only the feature's plan and step files, and the linked ClickUp task's status. Do not write application code.

1. **Set up the feature folder** as described below, so the plan is at `.plans/<feature>/plan.md`. If neither a plan file nor a ClickUp link was passed, ask for one. Then link the ClickUp task.
2. **Read before splitting.** Read the plan, the conventions, and the code the feature will touch. If earlier features have notes files, read those that affect this one.
3. **Settle open questions.** Ask the user about anything that would change the steps: unclear behaviour, conflicts between the plan and the code, new dependencies. Do not guess, and do not add anything the plan leaves out.
4. **Split into steps.**
   - Each step leaves the app working, with its checks passing, and can be reviewed on its own.
   - Order steps so each depends only on earlier ones.
   - Tests go in the same step as the code they cover.
   - An endpoint change keeps the backend, its tests and the frontend types in one step, as the root `CLAUDE.md` requires.
   - List every file with an estimated line count. Aim for about 200 lines, since estimates tend to run low. If a step could pass 10 files or 300 lines, split it.
5. **Show the split** as a short table (step, goal, files, estimated lines) and get the user's approval before writing the step files.
6. **Write the step files** next to `plan.md`, named `step_{sequence_number}_{step_feature_explanation}.md`, using the template below. If the folder already has steps, show what would change and ask first. Never alter or renumber a step that has a notes file.
7. **Check coverage.** Confirm that every requirement and "Done when" in the plan belongs to a step, sync the ClickUp status, then end with the final summary from the shared rules: the files written, any gaps or assumptions to review, and the first step to implement.

## Feature folder

Name the folder after the feature, in kebab-case. If `.plans/<feature>/plan.md` already exists and is not the file that was passed, ask before replacing it.

**ClickUp link**
1. Read the task or doc with the ClickUp tools (load them with ToolSearch if needed), including its description, checklists, subtasks, comments and linked docs that matter to the feature. If the link cannot be read, stop and say so. Do not plan from the title alone.
2. Write what it says to `plan.md`, with the link at the top. Keep every requirement and acceptance criterion. Do not add your own: list gaps and contradictions under "Open questions".
3. Only read from ClickUp here. The status sync at the end is the only change this command makes to the task.

**Plan file**
- Already at `.plans/<feature>/plan.md`: use it where it is.
- Anywhere else, and about this one feature: create the folder and move the file to `.plans/<feature>/plan.md`. Move it, do not leave a copy. If git tracks the file, say so first, because the move will show up as a deletion.
- Covers several features, such as `.plans/PLAN.md`: do not move it, because the other features still need it. If no feature or task was named, ask which one. Then write that part to `.plans/<feature>/plan.md`, with the shared rules and data model it relies on and a line naming the source file.

## ClickUp task

Put a `ClickUp:` line under the title of `plan.md`, in the format the shared rules give.

- **A task link was passed:** link that task.
- **A doc link or a plan file was passed:** if the plan already names a task, use it. Otherwise search ClickUp for one that matches the feature. Show the user what you found and let them confirm it, pick another or choose none. Never link a match without asking.
- **No match, or the user wants none:** write `ClickUp: none`. Do not create a task unless the user asks.
- **ClickUp cannot be reached:** leave the line out and tell the user. Planning from a file does not depend on it.

## Step template

```markdown
# <NN>. <Step title>

Status: planned
Plan: `plan.md`, <section>
Depends on: <earlier step files, or "nothing">

## Goal

<One or two sentences: what works after this step that did not before.>

## Changes

| File | Action | Est. lines | What changes |
|---|---|---|---|
| `backend/app/...` | add / edit / delete | 40 | ... |

Total: <n> files, about <n> lines

## Details

<Decisions the implementer must not have to guess: fields, routes, status codes, validation, UI states, names. New dependencies, if approved.>

## Out of scope

<Nearby work that belongs to a later step or is not planned.>

## Done when

- [ ] <Behaviour that can be checked, with the test or action that proves it>
- [ ] The checks pass

## Progress

- <YYYY-MM-DD> planned
```
