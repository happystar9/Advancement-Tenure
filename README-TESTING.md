# Testing

## Before opening a PR

Run every section below. Each one matches a CI check, so if it passes locally it
passes in the pipeline. Use the same versions as CI: Python 3.11, Node 22, pnpm 9.

## Frontend

From `frontend/`:

```bash
pnpm install --frozen-lockfile
pnpm lint
pnpm build
pnpm test
```

## Backend

From `backend/`, set up once:

```bash
python -m venv .venv
Bash: source .venv/bin/activate
PowerShell: .\.venv\Scripts\Activate.ps1
pip install --require-hashes -r requirements-dev-lock.txt
```

Then:

```bash
python -m ruff check app tests
python -m pyright
python -m pytest
```

## Backend integration tests

These run the real handlers and SQL against Postgres. They build a throwaway
`facultyreview_test` database inside the compose Postgres from the migrations, and roll
back every test, so your local data is never touched. SharePoint, Banner and email are
faked. With `docker compose up` running:

```bash
docker compose exec backend python -m pytest tests/integration
```

Plain `python -m pytest` outside the container skips them, because it cannot reach the
compose Postgres. In CI they run in the `Backend integration test` job.

## Security scan (Semgrep)

From the repo root. Needs [uv](https://docs.astral.sh/uv/). On Windows, run it in WSL.

```bash
uvx semgrep@1.175.0 scan --metrics=off --error --config p/default --config p/secrets backend/app frontend/src
```

For a false positive, add `# nosemgrep: <full-rule-id>` on that line. Never use a
bare `# nosemgrep`.

## Database migrations

Only needed if you changed `backend/db/` or `backend/schema.sql`. From the repo root:

```bash
git fetch origin main
python3 backend/db/lint_migrations.py --base origin/main
sh backend/db/dump-schema.sh
git diff --exit-code backend/schema.sql
```

If the diff shows changes, commit the regenerated `backend/schema.sql`.

To check `seed.sql` still loads, rebuild the local database (this deletes your
local data) and confirm `db_init` finishes without errors:

```bash
docker compose down -v && docker compose up --build
```

## Production image (optional)

Runs after merge to main; if it breaks, dev does not deploy. Frontend:

```bash
docker build --target production frontend
```

The backend production image pulls from `dockerrepo.snow.edu:5000`, so it only
builds where you have access to that registry.

## Scenario faculty checklist

Sign in as **Faculty Member** and pick a person whose last name starts with a stage number. Emails are `scenario.01@college.edu` through `scenario.32@college.edu`. Scenarios 01 to 28 are in Biology / Seed so chair (Archer) and dean (Fleming) responses resolve. Scenario 29 is in English / Seed, and scenarios 30 to 32 are in Biology / STEM. FET lead/members are Thomas Barnes, James Wheeler, and Edward Stone.

| Login name | Scenario |
|---|---|
| Alex 01 NoFET Unstarted | No FET, dossier unstarted |
| Blair 02 NoFET Partial | No FET, dossier partially done |
| Casey 03 FET NoDossier | Yes FET, no dossier docs |
| Drew 04 FET Partial | Yes FET, dossier partially done (not shared) |
| Ellis 05 Shared FET | Yes FET, dossier shared with FET |
| Finley 06 PastDue Locked | Dossier past due date, locked, shared with FET |
| Gray 07 Obs Done | FET has done course observations |
| Harper 08 CompReview | FET has done comprehensive review (Form D) |
| Indigo 09 LoR Done | FET has done letter of recommendation |
| Jordan 10 CandResp LoR | Candidate has responded to LoR |
| Kelly 11 DeanChair LoR | Dean and chair have responded to LoR; no candidate response |
| Logan 12 AllResp Idle | Candidate, dean, and chair have responded; FET has done nothing since |
| Morgan 13 Letter Revised | FET revised the letter after all responses and shared it again; candidate, dean, and chair responses were reset and show under "Your previous response" |
| Noah 14 Not Revised | All responses in and the letter was never revised; the FET lead can use "Revise Letter of Recommendation" to test a live revision |
| Oakley 15 Has Dissent | FET has letter of dissent |
| Parker 16 No Dissent | FET has no letter of dissent |
| Quinn 17 To A&T | FET has submitted to A&T |
| Riley 18 To Provost | A&T has submitted to Provost |
| Sawyer 19 To President | Provost has submitted to President |
| Taylor 20 To BoT | President has submitted to BoT |
| Union 21 BoT Done | BoT finished; no current open FET (past completed tenure only) |
| Vera 22 PastDossier 1 w/dissent | One past submitted dossier (with LoR + letter of dissent) + current open dossier (no FET) |
| Wade 23 PastDossier 2 | Two past submitted dossiers + current open dossier (no FET) |
| Xander 24 PastDossier 3 | Three past submitted dossiers + current open dossier (no FET) |
| Avery 25 Advancement Alone | Assistant Professor, ten semesters done, not up for tenure. Eligible to apply for Associate Professor on its own |
| Blake 26 Interim Assistant | Instructor in the semester before interim. Eligible to apply for Assistant Professor before that review starts |
| Cameron 27 Tenure Associate | Assistant Professor with ten semesters and seven years of employment. Eligible for Associate Professor while tenure is also due |
| Devon 28 Applied No FET | Same rank clock as 25, already applied, no FET assigned |
| Eden 29 Review Finished | Finished interim review with no later review; opening the dossier shows the new cycle choice |
| Emery 30 AA Pending | Dossier sent to Academic Affairs and waiting for approval. Locked for the faculty member; hidden from the FET |
| Frankie 31 AA Returned | Academic Affairs returned the dossier with a note (Faculty Development Plan missing) and extended the due date to 2026-12-11 |
| Gale 32 Extended Due | Past the calendar dossier due date, but an admin extension to 2026-12-11 keeps it editable |

Rebuild seed data with:

```bash
docker compose down -v && docker compose up --build
```
