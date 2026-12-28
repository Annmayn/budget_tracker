# Frontend conventions

React 19, TypeScript, Vite, plain CSS. Managed with `npm`. Run commands from `frontend/`.

- Lint: `npm run lint`
- Type-check and build: `npm run build`

Run both before calling a change done.

## Layout

```
src/
  main.tsx, App.tsx
  index.css        reset and design tokens (CSS variables)
  api/client.ts    the only place that calls fetch
  components/      UI used by two or more features
  features/<feature>/
    api.ts         request functions and types for this feature
    *.tsx          screens and components
```

## TypeScript

- Match the existing style: single quotes, no semicolons, 2 spaces, trailing commas.
- Imports include the extension (`./App.tsx`). Use `import type` for types.
- No `any`, and no `as` to silence an error. Use `unknown` and narrow it.
- No `enum` (the config forbids it). Use unions: `'expense' | 'income'`.

## Components

- Function declarations, one main component per file, default-exported, with the file named after it: `CategoryGrid.tsx`.
- Hooks are `useThing.ts`. Other files are `camelCase.ts`.
- Name props types `<Component>Props`.
- Keep state in the lowest component that needs it. Compute derived values during render instead of storing them.
- Use `useEffect` only to sync with something outside React, not to react to a click or derive state.

## Data

- Components call functions from the feature's `api.ts`, never `fetch`.
- Use relative URLs. `api/client.ts` adds the `/api/v1` prefix, and Vite proxies `/api` in development.
- Every screen that loads data handles loading, error and empty states.
- Disable submit while a request is in flight, so a double tap cannot add a transaction twice.
- The session is an `HttpOnly` cookie. Never keep tokens in `localStorage`. The last-used space id is fine there.

## Money

- Amounts stay strings. Do not use `Number()`, `parseFloat` or arithmetic on them. Totals come from the backend.
- Display every amount through one shared `Intl.NumberFormat` helper. Every currency has two decimals, KRW too.

## CSS

- Style components with CSS Modules next to them: `CategoryGrid.module.css`. No inline styles, except for dynamic values such as a category's colour.
- Colours, spacing and font sizes come from the variables in `index.css`.
- Design at 375px first, then add `min-width` queries.
- Tap targets are at least 44x44px. Inputs use at least 16px text, or iOS zooms in on focus.

## Accessibility

- Use real `<button>`, `<a>` and `<label>` elements. Icon-only buttons need an `aria-label`.
- Never show meaning by colour alone, such as income against expense.
