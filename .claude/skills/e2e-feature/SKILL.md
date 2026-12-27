---
name: e2e-feature
description: Take a feature from a ClickUp link or plan file to an open pull request, by running plan-feature, implement-step, review-step and finish-step for every step.
argument-hint: "[plan-file | clickup-link] [feature or task]"
disable-model-invocation: true
---

# Build a feature end to end

Input: $ARGUMENTS

Read `.claude/skills/feature-orchestrator/SKILL.md` first. Its rules apply here, except where "What is different" below says otherwise.

The command skills cannot be invoked with the Skill tool. For each phase, read `.claude/skills/<command>/SKILL.md` and follow it yourself.

## What is different

- **One session.** Do not stop for `/clear` between commands, and do not end each one with a final summary. Give a one-line update after each phase instead. Still record everything in the step files, so an interrupted run can resume.
- **One branch and one pull request.** All steps go on one branch, `feature/<feature>`, instead of a branch per step. A step may start when the earlier ones are finished and committed. They do not have to be in `main`.
- **Each step has its own base.** Record `base: <commit>` under the step's "Progress" when it starts, from `git rev-parse HEAD`. Measure and review only what changed since then: `step-size.sh <base>`, and `git diff <base>` plus untracked files.
- **Commits do not need asking for.** The user approved them by running this command.
- **The push does not need asking for,** within the limits under "Open the pull request".

## 1. Plan

1. Run `git status`. If there are uncommitted changes, ask what to do with them.
2. If the feature already has step files, skip planning. Show where it stands and resume at the next step, on its existing branch.
3. Otherwise follow `plan-feature`. Put the ClickUp match, the open questions and the proposed split to the user together. **This is the one planned stop:** get everything needed to finish without them, including approval of any new dependency.
4. Once the split is approved, run `git fetch` and create the branch: `git switch --no-track -c feature/<feature> origin/main`. If it already exists, ask.

## 2. Build each step

For each step in order:

1. **Implement.** Follow `implement-step`, without creating a branch. Commit as you go, as described under "Commits".
2. **Review.** Follow `review-step`. Have a fresh subagent do the reading and report findings without changing anything, because it has not seen the reasoning behind the code. Give it the step file, the base commit and the `review-step` skill file. Check each finding yourself before acting on it.
3. **Fix.** Fix every confirmed "Must fix" finding without asking. Fix a "Consider" finding only if it is small and inside the step. Record the rest as accepted, with the reason. Rerun the checks and the size script, and commit the fixes.
4. **Finish.** Follow `finish-step`. Its notes file is not committed. Then check that `git status` is clean, and go on to the next step. If a deviation makes a later step wrong, update that step file and list the change in the final summary.

## Commits

- One logical change per commit, in an order that makes sense to a reader: for example the migration and model, then the endpoint with its tests, then the frontend. A small step can be one commit. Never put a whole feature, or two steps, in one.
- Tests go with the code they cover, and the checks pass at every commit.
- Stage files by name, not with `git add -A`. Look at the staged diff for secrets and unrelated files.
- Follow the commit rules in the root `CLAUDE.md`. Do not rewrite commits that are already pushed.

## When to stop and ask

Stop only when going on would mean guessing or breaking a rule:

- The step is wrong, conflicts with the code, or needs a dependency nobody approved.
- The step will pass a size limit. Propose a split.
- A check or a "Must fix" finding is still failing after two real attempts.
- The work needs something only the user can do, such as a secret or an account.

Record where to resume, then give the final summary. Do not push unfinished work unless the user asks.

## 3. Open the pull request

Only when every step has a notes file, the checks pass on the whole branch and `git status` is clean:

1. Run `git fetch`. If `origin/main` has moved and conflicts with the branch, stop and ask.
2. Push the branch, as a command of its own: `git push -u origin feature/<feature>`.
3. Write the pull request body to a `.md` file in the scratchpad, then open one pull request into `main`, also as a command of its own: `gh pr create --base main --head feature/<feature> --title "<title>" --body-file <file>.md`. The body has what changed, step by step, what needs reviewing, how it was tested and what is left open.

`.claude/hooks/guard_push.py` lets exactly these two commands run without a prompt. Any other form, such as chaining them with `cd` or adding an option, makes it ask.

Running this command is the user's permission for this push and this pull request, and nothing else. Never push to `main`, force-push, push another branch or merge the pull request. If a permission prompt appears, leave it to the user. If it is refused, stop and report that the branch is ready locally.

## Final summary

Use the final summary from the shared rules, for the whole feature, with the pull request link as the first line:

- **Changed:** what the feature does now, one bullet per step.
- **Needs your review:** deviations, accepted findings, changes to the plan, and the parts of the code that most need a human look.
- **Good to know:** check results, number of commits, total size, ClickUp status, and anything needed to try it, such as a migration or a new `.env` value.
- **Next:** review and merge the pull request.
