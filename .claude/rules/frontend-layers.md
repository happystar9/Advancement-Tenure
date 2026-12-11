# Frontend layers

- Fetch functions go in `api/`. No React.
- If it has React state or query cache, it goes in `hooks/` and calls `api/`.
- Pages and components import hooks, not `api/`.
- Plain logic with no React and no fetching goes in `lib/<feature>/`, mirroring the `components/` folders.
- Routing pieces (auth guards, layouts, redirects) go in `routing/`. `pages/` holds only pages.
