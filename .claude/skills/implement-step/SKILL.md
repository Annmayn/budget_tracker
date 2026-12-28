---
name: implement-step
description: Implement exactly what one step file describes, and nothing more.
argument-hint: "[step-file]"
disable-model-invocation: true
---

# Implement a step

Step file: $ARGUMENTS

Read `.claude/skills/feature-orchestrator/SKILL.md` first. It defines the session rules, how to choose the step when none was passed, the step status, the ClickUp sync, the size limits and the conventions.

## Before writing code

1. Choose the step. If it already has a notes file, or an earlier step is not `finished`, tell the user and ask before going on.
2. Run `git status`. If there are uncommitted changes, ask what to do with them: they would mix with this step's diff. If the step's status is `implementing` and they are its own unfinished work, continue from there on the current branch and skip the next item.
3. Create and switch to a fresh branch off `main`, named after the feature and step: `git switch -c <feature>/step-01-add-models main`. Run `git fetch` first, and if `main` is behind `origin/main`, ask before going on. If the branch already exists, or an earlier step this one depends on is not in `main` yet, stop and ask. Do not branch off another step's branch unless the user says to.
4. Read the step file, the notes of the step before it and of any step it depends on, the conventions, and the files it will change. Where the notes and the step file disagree, the notes describe what was really built. If that changes what this step should do, ask.
5. Set the status to `implementing` and sync ClickUp. If it already was, read "Progress" to see where to resume.

## Implement

- Build everything in the step file and only that. Follow its file list, names and decisions.
- Do not refactor, fix or improve anything outside the step. Mention it to the user instead.
- A small unlisted change that the step cannot work without, such as an import or registering a router, is allowed. Report it as a deviation.
- Stop and ask if the step is wrong, unclear, conflicts with the code or conventions, or needs a dependency it does not name. Do not quietly choose another design.
- If the step is going to pass a size limit, stop at a working point and propose how to split the rest.

## Before reporting

1. Run the checks for each side you touched, and fix failures this step caused.
2. Go through "Done when" and verify each item.
3. Run the step-size script.
4. Record every deviation with its reason under "Progress", and set the status to `implemented`. If the work stops before the step is complete, leave it as `implementing` and record where to resume.

End with the final summary from the shared rules. It covers what was built, the check and "Done when" results, the size, and every deviation with its reason. Do not commit, tick boxes in the step file or create the notes file. Next, in a new session, is `/finish-step <step-file>`.
