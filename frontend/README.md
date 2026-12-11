# Frontend

React 19 + Vite app, styled with Tailwind. It runs as the `frontend` service in `docker compose up`,
which runs `pnpm install` and then `pnpm dev`.

## Scripts

Run with pnpm inside `frontend/`:

- `pnpm dev` starts the Vite dev server (compose runs this for you)
- `pnpm build` builds for production
- `pnpm preview` serves the production build locally
- `pnpm lint` runs ESLint
- `pnpm test` runs the Vitest tests once

## Tests

Tests live in `frontend/tests/` and cover pure logic and a few critical components. Vitest only picks
up files matching `tests/**/*.test.{js,jsx}` and runs them in jsdom, so a test file anywhere else will
not run.

## Config

`API_PROXY_TARGET` is where the Vite dev server sends `/api` requests (the backend). If it is blank,
there is no proxy and `/api` calls from the dev server fail. It only affects the dev server, not the
production build.
