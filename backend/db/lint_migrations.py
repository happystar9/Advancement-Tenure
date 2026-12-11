"""Static rules CI enforces on backend/db/migrations. Standard library plus git.

Usage: python3 backend/db/lint_migrations.py [--base <git ref of main>]

Each rule exists because breaking it can wedge a deploy or make environments
disagree: the migration Job runs inside an Argo CD sync, and a failure blocks it.

Every migration:
* is named YYYYMMDDHHMMSS_snake_case.sql, with a version no other file uses.
* if transactional (the default), opens with a block of SET LOCALs that sets a
  non-zero lock_timeout, and never removes it later (zero, DEFAULT, RESET,
  set_config), so a migration queued behind a long transaction fails fast and
  the sync retries instead of stalling every query on the table.
* if transaction:false, holds exactly one statement, a CONCURRENTLY index
  operation: the only reason to leave the transaction.
* never touches session_replication_role (it disables foreign keys and triggers).

Against main (--base):
* a merged migration is never edited, deleted or renamed: it has already run on
  dev. The one exception is a migration that failed everywhere it ran; its version
  is added to never-applied.txt in the same change, and only that change may edit
  it. Each repair adds its own line. The baseline can never be declared.
* every new migration sorts after every migration on main, or dbmate would apply
  it out of order on dev but in order on a fresh database.
"""

import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

DB_DIR = Path(__file__).resolve().parent
MIGRATIONS_DIR = DB_DIR / "migrations"
NEVER_APPLIED_FILE = DB_DIR / "never-applied.txt"
REPO_MIGRATIONS_PATH = "backend/db/migrations"
REPO_NEVER_APPLIED_PATH = "backend/db/never-applied.txt"
BASELINE_VERSION = "20260101000000"

FILE_NAME = re.compile(r"^(\d{14})_[a-z0-9]+(?:_[a-z0-9]+)*\.sql$")
UP_MARKER = re.compile(r"^--\s*migrate:up\b(.*)$", re.MULTILINE)
DOWN_MARKER = re.compile(r"^--\s*migrate:down\b", re.MULTILINE)
SET_LOCAL = re.compile(r"^SET\s+LOCAL\s", re.IGNORECASE)
LOCK_TIMEOUT = re.compile(
    r"^SET\s+(?:LOCAL\s+|SESSION\s+)?lock_timeout\s*(?:=|TO)\s*'?([^';\s]+)'?",
    re.IGNORECASE,
)
UNSET_LOCK_TIMEOUT = re.compile(
    r"^RESET\s+lock_timeout\b|set_config\s*\(\s*'lock_timeout'", re.IGNORECASE
)
ZERO_DURATION = re.compile(r"^0+(\.0*)?\s*(us|ms|s|min|h|d)?$", re.IGNORECASE)
CONCURRENT_STATEMENT = re.compile(
    r"^(CREATE\s+(UNIQUE\s+)?INDEX\s+CONCURRENTLY|DROP\s+INDEX\s+CONCURRENTLY"
    r"|REINDEX\s+(INDEX|TABLE|SCHEMA)\s+CONCURRENTLY)\b",
    re.IGNORECASE,
)
DOLLAR_QUOTE = re.compile(r"\$(?:[A-Za-z_][A-Za-z0-9_]*)?\$")


def version_of(name):
    match = FILE_NAME.match(name)

    return match.group(1) if match else None


def _end_of_quoted(sql, start):
    quote = sql[start]
    allows_escapes = quote == "'" and start > 0 and sql[start - 1] in "eE"
    end = start + 1

    while end < len(sql):
        if allows_escapes and sql[end] == "\\":
            end += 2
        elif sql[end] == quote and sql[end + 1 : end + 2] == quote:
            end += 2
        elif sql[end] == quote:
            return end + 1
        else:
            end += 1

    return len(sql)


def _end_of_dollar_quoted(sql, start, tag):
    end = sql.find(tag, start + len(tag))

    return len(sql) if end == -1 else end + len(tag)


def statements(sql):
    """Splits on ; outside comments, string literals and dollar quotes."""
    found, current, i = [], [], 0

    while i < len(sql):
        dollar = DOLLAR_QUOTE.match(sql, i)

        if sql.startswith("--", i):
            newline = sql.find("\n", i)
            i = len(sql) if newline == -1 else newline
        elif sql.startswith("/*", i):
            close = sql.find("*/", i + 2)
            i = len(sql) if close == -1 else close + 2
        elif sql[i] in "'\"":
            end = _end_of_quoted(sql, i)
            current.append(sql[i:end])
            i = end
        elif dollar:
            end = _end_of_dollar_quoted(sql, i, dollar.group(0))
            current.append(sql[i:end])
            i = end
        elif sql[i] == ";":
            found.append("".join(current))
            current = []
            i += 1
        else:
            current.append(sql[i])
            i += 1

    found.append("".join(current))

    return [" ".join(part.split()) for part in found if part.strip()]


def _removes_lock_timeout(statement):
    match = LOCK_TIMEOUT.match(statement)

    if match:
        value = match.group(1)

        return value.upper() == "DEFAULT" or bool(ZERO_DURATION.match(value))

    return bool(UNSET_LOCK_TIMEOUT.search(statement))


def _opens_with_lock_timeout(found):
    for statement in found:
        if not SET_LOCAL.match(statement):
            return False

        if LOCK_TIMEOUT.match(statement) and not _removes_lock_timeout(statement):
            return True

    return False


def lint_up_section(name, options, up_sql):
    found = statements(up_sql)

    if "transaction:false" in options:
        is_single_concurrent = len(found) == 1 and CONCURRENT_STATEMENT.match(found[0])

        if not is_single_concurrent:
            return [f"{name}: transaction:false is only for one CREATE/DROP INDEX or REINDEX ... CONCURRENTLY"]

        return []

    errors = []

    if not _opens_with_lock_timeout(found):
        errors.append(f"{name}: must open with SET LOCAL lock_timeout = '5s'; (only other SET LOCALs may precede it)")

    for statement in found:
        if _removes_lock_timeout(statement):
            errors.append(f"{name}: removes the lock timeout: {statement!r}")

    return errors


def lint_file(name, text):
    if not version_of(name):
        return [f"{name}: name must be YYYYMMDDHHMMSS_snake_case.sql"]

    if "session_replication_role" in text.lower():
        return [f"{name}: session_replication_role disables foreign keys and triggers"]

    up = UP_MARKER.search(text)
    down = DOWN_MARKER.search(text)

    if not up or not down or down.start() < up.start():
        return [f"{name}: needs a -- migrate:up section followed by a -- migrate:down section"]

    return lint_up_section(name, up.group(1), text[up.end():down.start()])


def lint_versions(current):
    errors = []
    seen = {}

    for name in sorted(current):
        version = version_of(name)

        if not version:
            continue

        if version in seen:
            errors.append(f"{name}: version {version} is also used by {seen[version]}")

        seen.setdefault(version, name)

    return errors


def lint_history(current, merged, declared_now):
    """declared_now: versions this change newly lists in never-applied.txt."""
    errors = []
    may_edit = set(declared_now) - {BASELINE_VERSION}

    for name, text in merged.items():
        if version_of(name) in may_edit:
            continue

        if name not in current:
            errors.append(f"{name}: a merged migration was deleted or renamed; fix forward with a new file")
        elif current[name] != text:
            errors.append(f"{name}: a merged migration was edited; fix forward with a new file")

    newest_merged = max((version_of(name) or "" for name in merged), default="")

    for name in current:
        if name not in merged and (version_of(name) or "") <= newest_merged:
            errors.append(f"{name}: new migrations must sort after {newest_merged}, the newest on main")

    return errors


def parse_never_applied(text):
    """Counts each listed version: a repeat repair of one migration adds a new line."""
    lines = (line.split("#")[0].strip() for line in text.splitlines())

    return Counter(line for line in lines if line)


def _git_show(base, path):
    shown = subprocess.run(["git", "show", f"{base}:{path}"], capture_output=True, text=True)

    return shown.stdout if shown.returncode == 0 else None


def read_merged(base):
    listed = subprocess.run(
        ["git", "ls-tree", "--name-only", f"{base}:{REPO_MIGRATIONS_PATH}"],
        capture_output=True,
        text=True,
    )

    if listed.returncode != 0:
        return {}

    return {name: _git_show(base, f"{REPO_MIGRATIONS_PATH}/{name}") for name in listed.stdout.split()}


def read_declared_now(base):
    on_main = parse_never_applied(_git_show(base, REPO_NEVER_APPLIED_PATH) or "")
    here = parse_never_applied(NEVER_APPLIED_FILE.read_text())

    return set(here - on_main)


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", help="git ref of main to compare against")
    args = parser.parse_args(argv)

    current = {path.name: path.read_text() for path in sorted(MIGRATIONS_DIR.iterdir())}
    errors = [error for name, text in current.items() for error in lint_file(name, text)]
    errors += lint_versions(current)

    if args.base:
        errors += lint_history(current, read_merged(args.base), read_declared_now(args.base))

    for error in errors:
        print(f"::error::{error}")

    print(f"checked {len(current)} migrations, {len(errors)} problems")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
