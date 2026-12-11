# Private environment variables

- Do not open, read, search, copy, or display private environment files, including `.env`, `.env.*`, and any file designated as containing real credentials or environment values.
- Do not inspect runtime environment variable values through commands, scripts, process inspection, logs, or tools. Do not run `env`, `printenv`, `set`, or equivalent commands to reveal them.
- Do not send private environment values to external services or include them in code, documentation, tool output, commits, or messages.
- Exclude private environment files from searches. Checking their filenames, existence, Git tracking, or ignore status is allowed without reading their contents.
- Use `example.env` only as a placeholder template. If it contains real private values, treat it as private too.
- When configuration troubleshooting requires a private value, ask the user to check it locally and report only the non-sensitive result. Do not ask the user to paste secrets.
- Schema changes are new migration files in `backend/db/migrations/`, created with `backend/db/new-migration.sh`. Never edit a migration that is already on main
- Ask and show me what you are adding before adding anything to README.md 