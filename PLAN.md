# Budget Tracker: Plan

A mobile-first expense tracker in the spirit of Monefy: open the app, tap a
category, type an amount, done.

## Stack

- **Frontend:** React + TypeScript + Vite (already set up), plain CSS
- **Backend:** FastAPI (already set up) + SQLModel
- **Database:** SQLite, a single file. Move to Postgres only if we need to.
- **Auth:** email + password, with a session cookie

## Data model

Everything except `exchange_rates` belongs to a team, and every query filters by `team_id`.

| Table | Columns |
|---|---|
| `teams` | id, name, main_currency, secondary_currency (optional), secondary_rate (optional), created_at |
| `users` | id, team_id (required), name, email (unique), password_hash, created_at |
| `sessions` | id, user_id, token_hash, expires_at |
| `categories` | id, team_id, name, icon, color, type (`expense` / `income`) |
| `transactions` | id, team_id, user_id, category_id, amount, currency, rate_to_main, date, note, created_at |
| `exchange_rates` | date, base, quote, rate (unique on date + base + quote) |

## Rules

**Teams**
- Sign-up creates the team first, then the user inside it, in one database transaction.
- A user belongs to exactly one team. Everyone in a team sees the same data.

**Money**
- Store amounts as integers in the currency's smallest unit (1050 = $10.50), never floats.
  KRW has no decimals (1050 = ₩1050); the other five supported currencies have two.
- Store rates as decimals. A rate means: 1 unit of `base` = `rate` units of `quote`.

**Currencies**
- Supported at launch: USD, EUR, NPR, CAD, INR, KRW. Others are nice to have, added later.
- A transaction can be in any supported currency. Totals are shown in the team's main currency.
- `rate_to_main` is saved with each transaction (1 if it is already in the main currency).
  It is prefilled with that day's rate, and the user can type their own.
- The secondary currency is display only. It is converted from the main currency using:
  - `secondary_rate`, if the user set one, or
  - the exchange rate on the transaction's date, if they left it empty.
- Totals in the secondary currency are the sum of the converted transactions.
- If a day has no rate (weekend, holiday), use the most recent earlier one.
- If no rate can be found, ask for a manual one. Never guess or silently use 1.
- The main currency can't be changed once the team has transactions.

## First 10 tasks

1. **Project setup.** Commit the `frontend/` + `backend/` layout, ignore `.venv` and the
   database file, proxy `/api` from Vite to FastAPI, and add a short root README.
   *Done when:* the frontend shows a response from `/api/health`.

2. **Database and first tables.** Add SQLModel and SQLite, with `teams`, `users` and
   `sessions`. Create tables on startup; add migrations before there is real data to keep.
   *Done when:* a test creates a team and a user in it, and a user without a team is rejected.

3. **Sign-up, login, logout (API).** Sign-up takes team name, main currency, name, email and
   password. Add a `current_user` dependency for protected routes.
   *Done when:* tests cover sign-up, login, a wrong password, and a failed sign-up leaving no team behind.

4. **Mobile app shell and auth screens.** Remove the Vite demo page. Add a phone-width layout,
   large tap targets, and sign-up / login screens.
   *Done when:* you can sign up and log in at 375px wide.

5. **Categories.** Add the table and list endpoint, and give each new team a default set
   (Food, Transport, Home, Salary, and so on).
   *Done when:* a new team sees its categories and cannot see another team's.

6. **Transactions (API).** Create, list by month, edit and delete, in the main currency only.
   *Done when:* tests cover all four, plus access from another team being refused.

7. **Add-transaction screen.** Number keypad, category grid, date (today by default),
   optional note.
   *Done when:* an expense can be added in a few taps.

8. **Home screen.** Month switcher, balance, donut chart by category, and the transaction list.
   Tap a transaction to edit or delete it.
   *Done when:* adding an expense updates the balance and chart.

9. **Multiple currencies.** Add `exchange_rates` and a service that fetches a day's rate from
   Frankfurter and caches it. Use its v2 API (`https://api.frankfurter.dev/v2/rates`, no key):
   it has all six currencies, including past dates, while v1 has no NPR. Add a currency picker
   and an editable rate to the add screen.
   *Done when:* an expense in another currency counts correctly in the main-currency total.

10. **Secondary currency.** Add a settings screen to choose the secondary currency and either
    a fixed rate or the daily rate. Show the secondary amount under the main one.
    *Done when:* totals are correct in both modes, and turning it off hides them.

## Not now

Inviting people to a team, roles, budgets, recurring transactions, multiple accounts,
transfers, custom categories, CSV export, offline mode, native apps.

Inviting people can wait (decided). Until it is built, each team has one member.
