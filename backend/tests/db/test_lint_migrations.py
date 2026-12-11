from db.lint_migrations import (
    BASELINE_VERSION,
    lint_file,
    lint_history,
    lint_versions,
    parse_never_applied,
    statements,
)

GOOD = """-- migrate:up
-- Keep it compatible with the build still serving.
SET LOCAL lock_timeout = '5s';

ALTER TABLE review ADD COLUMN note TEXT;

-- migrate:down
"""

CONCURRENT = """-- migrate:up transaction:false
CREATE INDEX CONCURRENTLY review_note_idx ON review (note);

-- migrate:down
"""


def test_accepts_a_migration_that_opens_with_the_lock_timeout():
    assert lint_file("20261029120000_add_note.sql", GOOD) == []


def test_rejects_a_name_that_is_not_timestamp_and_snake_case():
    assert lint_file("20261029_add-note.sql", GOOD) != []
    assert lint_file("20261029120000_AddNote.sql", GOOD) != []


def test_rejects_a_migration_without_the_lock_timeout_first():
    sql = GOOD.replace("SET LOCAL lock_timeout = '5s';", "")

    assert lint_file("20261029120000_add_note.sql", sql) != []


def test_rejects_a_migration_missing_the_down_section():
    sql = GOOD.replace("-- migrate:down", "")

    assert lint_file("20261029120000_add_note.sql", sql) != []


def test_rejects_session_replication_role():
    sql = GOOD + "SET session_replication_role = replica;\n"

    assert lint_file("20261029120000_add_note.sql", sql) != []


def test_allows_transaction_false_for_one_concurrent_index():
    assert lint_file("20261029120000_index_note.sql", CONCURRENT) == []


def test_rejects_transaction_false_for_anything_else():
    sql = CONCURRENT.replace(
        "CREATE INDEX CONCURRENTLY review_note_idx ON review (note);",
        "ALTER TABLE review ADD COLUMN note TEXT;",
    )

    assert lint_file("20261029120000_index_note.sql", sql) != []


def test_rejects_transaction_false_with_a_second_statement():
    sql = CONCURRENT.replace("(note);", "(note);\nALTER TABLE review ADD COLUMN note TEXT;")

    assert lint_file("20261029120000_index_note.sql", sql) != []


def test_accepts_new_migrations_that_sort_after_main():
    merged = {"20261029120000_a.sql": GOOD}
    current = {**merged, "20261030120000_b.sql": GOOD}

    assert lint_history(current, merged, set()) == []


def test_rejects_a_new_migration_older_than_the_newest_on_main():
    merged = {"20261029120000_a.sql": GOOD}
    current = {**merged, "20261028120000_b.sql": GOOD}

    assert lint_history(current, merged, set()) != []


def test_rejects_editing_or_deleting_a_merged_migration():
    merged = {"20261029120000_a.sql": GOOD}

    assert lint_history({"20261029120000_a.sql": GOOD + "-- edit\n"}, merged, set()) != []
    assert lint_history({}, merged, set()) != []


def test_allows_editing_a_merged_migration_listed_as_never_applied():
    merged = {"20261029120000_a.sql": GOOD}
    current = {"20261029120000_a.sql": GOOD + "-- edit\n"}

    assert lint_history(current, merged, {"20261029120000"}) == []


def test_accepts_other_set_locals_before_the_lock_timeout():
    sql = GOOD.replace("SET LOCAL lock_timeout", "SET LOCAL statement_timeout = '1min';\nSET LOCAL lock_timeout")

    assert lint_file("20261029120000_add_note.sql", sql) == []


def test_rejects_a_lock_timeout_after_another_statement():
    sql = GOOD.replace(
        "SET LOCAL lock_timeout = '5s';\n\nALTER TABLE review ADD COLUMN note TEXT;",
        "ALTER TABLE review ADD COLUMN note TEXT;\nSET LOCAL lock_timeout = '5s';",
    )

    assert lint_file("20261029120000_add_note.sql", sql) != []


def test_rejects_a_zero_lock_timeout():
    sql = GOOD.replace("'5s'", "0")

    assert lint_file("20261029120000_add_note.sql", sql) != []


def test_rejects_removing_the_lock_timeout_later():
    for removal in ["SET lock_timeout = 0;", "SET LOCAL lock_timeout TO DEFAULT;", "RESET lock_timeout;"]:
        sql = GOOD.replace("-- migrate:down", f"{removal}\n\n-- migrate:down")

        assert lint_file("20261029120000_add_note.sql", sql) != [], removal


def test_statements_ignore_semicolons_in_strings_comments_and_dollar_quotes():
    sql = """SET LOCAL lock_timeout = '5s';
-- a comment; with a semicolon
INSERT INTO doc_type (type, mime) VALUES ('a;b', 'it''s; fine');
CREATE FUNCTION f() RETURNS int AS $$ SELECT 1; $$ LANGUAGE sql;
"""

    assert len(statements(sql)) == 3


def test_rejects_two_migrations_with_one_version():
    current = {"20261029120000_a.sql": GOOD, "20261029120000_b.sql": GOOD}

    assert lint_versions(current) != []


def test_never_allows_editing_the_baseline():
    name = f"{BASELINE_VERSION}_baseline.sql"
    merged = {name: GOOD}
    current = {name: GOOD + "-- edit\n"}

    assert lint_history(current, merged, {BASELINE_VERSION}) != []


def test_counts_each_never_applied_line_so_a_repeat_repair_is_new():
    on_main = parse_never_applied("# header\n20261029120000\n")
    here = parse_never_applied("# header\n20261029120000\n20261029120000  # second repair\n")

    assert set(here - on_main) == {"20261029120000"}
    assert set(on_main - on_main) == set()
