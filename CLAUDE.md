# Budget Tracker

Mobile-first expense tracker. `frontend/` is React + TypeScript + Vite, `backend/` is FastAPI + Postgres.

This file applies to both. Side-specific conventions are in `backend/CLAUDE.md` and `frontend/CLAUDE.md`.
The local plan, if present, is `.plans/PLAN.md` (not committed). Follow its rules and "Not now" list.

## Code

- Build only what the current task needs. No abstraction until there are two real uses for it.
- Ask before adding a dependency.
- Organise by feature, and use the same feature name on both sides: `auth`, `spaces`, `categories`, `transactions`.
- Use the domain words from the data model everywhere: `space`, `transaction`, `category`. Not `workspace`, `expense entry`, `tag`.
- Comments explain why, not what.
- Never commit secrets. They go in `.env`, with a placeholder in `.env.example`.

## API contract

- All routes start with `/api/v1`. The prefix is set once on each side (`app/main.py`, `api/client.ts`), not repeated per route. Space data lives under `/api/v1/spaces/{space_id}/...`.
- Paths are plural nouns in kebab-case: `/api/v1/spaces/{space_id}/exchange-rates`.
- JSON fields are `snake_case` on both sides. The frontend does not rename them.
- Errors use FastAPI's `{"detail": ...}` shape and a matching status code.
- When an endpoint changes, update the backend, its tests and the frontend types together.

## Money and dates

- Money is a decimal string in JSON (`"10.50"`), never a JSON number and never cents.
- The backend does all money arithmetic. The frontend only formats and displays.
- Currencies are ISO 4217 codes (`"NPR"`). An amount is always shown or sent with its currency known.
- A transaction's `date` is a plain `YYYY-MM-DD` with no timezone. Timestamps such as `created_at` are UTC ISO 8601.

## Git

- Commit subjects are short and imperative: `add category picker`.
- One logical change per commit. Lint and tests pass before committing.
- Never run `git push` without asking the developer first and getting a yes to that question. This applies every time, whatever the request said: "commit and push" is permission to commit, not to push. Name the branch and remote when asking. A yes covers that one push only. The same goes for anything that pushes for you, such as `gh pr create`.
- The one exception is `/e2e-feature`: when the developer runs it, that is the yes for pushing its own `feature/<feature>-step-<NN>-<explanation>` branches and opening one pull request for each. It never covers `main`, a force-push or another branch.
