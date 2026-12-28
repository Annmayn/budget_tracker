---
name: e2e-feature
description: Take a feature from a ClickUp link or plan file to one open pull request per step, by running plan-feature, implement-step, finish-step and review-step for every step.
argument-hint: "[plan-file | clickup-link] [feature or task]"
disable-model-invocation: true
---

# Build a feature end to end

Input: $ARGUMENTS

Read `.claude/skills/feature-orchestrator/SKILL.md` first. Its rules apply here, except where "What is different" below says otherwise.

The command skills cannot be invoked with the Skill tool. For each phase, read `.claude/skills/<command>/SKILL.md` and follow it yourself.

## What is different

- **Decide, do not ask.** Where a command skill says to ask, confirm or get approval, make the decision yourself, record it and carry on. Ask only about the blocking cases under "Decisions".
- **One session.** Do not stop for `/clear` between commands, and do not end each one with a final summary. Give a one-line update after each phase instead. Still record everything in the step files, so an interrupted run can resume.
- **Stacked branches, one pull request per step.** Each step has its own branch, `feature/<feature>-step-<NN>-<explanation>` in kebab-case, such as `feature/spaces-step-01-add-models`. The first starts from `origin/main` and each later one from the previous step's branch. A step may start when the earlier ones are finished and their pull requests are open. They do not have to be in `main`.
- **Each step has its own base.** When it starts, record `branch: <branch>` and `base: <commit>` under the step's "Progress", with the commit from `git rev-parse HEAD`. Measure and review only what changed since then: `step-size.sh <base>`, and `git diff <base>` plus untracked files.
- **Commits do not need asking for.** The user approved them by running this command.
- **The push does not need asking for,** within the limits under "Open the step's pull request".

## 1. Plan

1. Run `git status`. Uncommitted changes that are not this feature's own unfinished work are a blocking question: never commit, stash or discard them yourself.
2. If the feature already has step files, skip planning. Show where it stands. If a finished step has a `branch:` line but no `pr:` line, check with `gh pr list --head <branch> --state all` and open its pull request if there is none. Then resume at the next step, on its existing branch if it has one.
3. Otherwise follow `plan-feature`. Show the split, then go straight on without waiting for approval.
   - If the plan covers several features and none was named, take the first one that is not built yet.
   - Link a ClickUp task only if it clearly is this feature. If in doubt, write `ClickUp: none`.
   - Look for blocking questions in the whole feature now, and ask them together, so the rest can run without the user.

## 2. Build each step

For each step in order:

1. **Branch.** For the first step, run `git fetch`, then `git switch --no-track -c <step branch> origin/main`. For later steps, run `git switch --no-track -c <step branch> <previous step's branch>`. If the name is taken by other work, add a suffix, such as `-2`.
2. **Implement.** Follow `implement-step`, but not its branch instructions. Commit as you go, as described under "Commits".
3. **Write the notes.** Follow `finish-step`. The notes file is not committed. If a deviation makes a later step wrong, update that step file and list the change in the final summary.
4. **Review.** Follow `review-step`. Have a fresh subagent do the reading and report findings without changing anything, because it has not seen the reasoning behind the code. Give it the step file, the notes file, the base commit and the `review-step` skill file. Check each finding yourself before acting on it.
5. **Fix and close.** Fix every confirmed "Must fix" finding without asking. Fix a "Consider" finding only if it is small and inside the step. Record the rest as accepted, with the reason. Rerun the checks and the size script, and commit the fixes. Then close the step as `review-step` describes, which updates the notes and sets the status to `finished`. If a fix makes a later step wrong, update that step file too.
6. **Open the pull request** as described under "Open the step's pull request", then go on to the next step.

## Commits

- One logical change per commit, in an order that makes sense to a reader: for example the migration and model, then the endpoint with its tests, then the frontend. A small step can be one commit. Never put a whole feature, or two steps, in one.
- Tests go with the code they cover, and the checks pass at every commit.
- Stage files by name, not with `git add -A`. Look at the staged diff for secrets and unrelated files.
- Follow the commit rules in the root `CLAUDE.md`. Do not rewrite commits that are already pushed.

## Decisions

Make simple decisions yourself: names, layout, wording, validation details, defaults, the order and split of steps, and small gaps or contradictions in the plan. Choose in this order:

1. What the plan, the `CLAUDE.md` files and `.plans/PLAN.md` say.
2. How the existing code already does it.
3. The simplest option that is easy to change later.

Do not use a decision to add scope. Record each one under the step's "Progress" as `decided: <choice>, because <reason>`, or under "Decisions" in `plan.md` if it was made while planning. If a step will pass a size limit, split the rest into a new step and carry on.

A question is **blocking** only if no safe choice exists:

- The plan can be read in ways that lead to clearly different features, and nothing in the repo settles it.
- It needs a new dependency that the plan does not name. The root `CLAUDE.md` requires a yes.
- It could lose data, weaken security or access rules, or break a rule in `.plans/PLAN.md`.
- It needs something only the user has, such as a secret, an account or a decision about uncommitted work.
- A check or a "Must fix" finding still fails after two real attempts.

Before asking, finish any work that does not depend on the answer. Ask all open questions at once, each with a recommended answer. If the run has to end there, record where to resume and give the final summary, with the pull requests opened so far. Do not push unfinished work unless the user asks.

## Open the step's pull request

Do this for each step, once its status is `finished`, the checks pass and `git status` is clean:

1. Push the step's branch, as a command of its own: `git push -u origin feature/<feature>-step-<NN>-<explanation>`.
2. Write the pull request body to a `.md` file in the scratchpad, then open the pull request, also as a command of its own: `gh pr create --base <base> --head <step branch> --title "<title>" --body-file <file>.md`.
   - `<base>` is `main` for the first step and the previous step's branch for the others, so each pull request shows only its own step. If the previous step's pull request is already merged, use `main`.
   - The body has what changed, the decisions made, what needs reviewing, how it was tested and what is left open. It starts with the step's place in the feature, such as "Step 2 of 4", and a link to the pull request it builds on, if any.
3. Record the link under the step's "Progress" as `pr: <url>`.

After the last step, run `git fetch`. If `origin/main` now conflicts with the branches, merge it into the lowest branch that is not merged yet, then merge each branch into the next one up. Resolve the conflicts, rerun the checks on each branch and push each with the command above. Ask only if a conflict cannot be resolved without dropping someone's work.

`.claude/hooks/guard_push.py` lets exactly these two commands run without a prompt. Any other form, such as chaining them with `cd` or adding an option, can prompt.

Running this command is the user's permission for pushing these step branches and opening their pull requests, and nothing else. Never push to `main`, force-push, push another branch or merge a pull request. If a permission prompt appears, leave it to the user. If it is refused, stop and report which branches are ready locally.

## Final summary

Use the final summary from the shared rules, for the whole feature, with these sections in this order:

- **Changed:** what the feature does now, one bullet per step.
- **Decisions made for you:** every decision a user might have made differently, one bullet each: what was chosen, why, and what to change to undo it. Put this section right after "Changed". Leave out trivial ones, and write "None" if there were none.
- **Needs your review:** deviations, accepted findings, changes to the plan, and the parts of the code that most need a human look.
- **Good to know:** check results, number of commits, total size, ClickUp status, and anything needed to try it, such as a migration or a new `.env` value.
- **Next:** review and merge the pull requests in order, with a merge commit, not a squash. Delete each branch after merging it, so GitHub points the next pull request at `main`.
- **Pull requests:** one line per step, in step order, as `<very brief step summary>: <full pull request URL>`, such as `Login and logout: https://github.com/<owner>/<repo>/pull/14`. Write the URL out in full, not as a markdown link, because a terminal may not show where a link points. Use the same format whenever you list the pull requests. This section is the very end of the message: write nothing after it, and do not put the links anywhere else in the summary.
