"""Transaction, savepoint and advisory-lock behavior against a real Postgres."""

import pytest
from psycopg.errors import UniqueViolation

from app.db import query, try_advisory_lock, with_transaction
from app.repositories.fet_teams.fet_review_write import save_fet_team
from tests.integration.factories import make_cast, make_faculty
from tests.integration.integration_db import open_test_connection

pytestmark = pytest.mark.integration

LOCK_KEY = 990_001


async def faculty_count():
    return (await query("SELECT COUNT(*) AS count FROM faculty")).rows[0]["count"]


def test_each_test_starts_from_an_empty_database(run):
    async def add_someone():
        await make_faculty("Left", "Behind")

    run(add_someone)

    assert run(faculty_count) == 0


def test_failed_transaction_undoes_every_write_in_it(run):
    async def scenario():
        async def write_then_fail(client):
            await client.query(
                """INSERT INTO faculty (banner_id, first_name, last_name, email, role_id)
                   VALUES ('ROLLBACK1', 'Roll', 'Back', 'roll.back@test.example',
                           (SELECT id FROM role WHERE name = 'faculty_member'))""",
            )
            raise RuntimeError("stop here")

        with pytest.raises(RuntimeError):
            await with_transaction(write_then_fail)

        return await faculty_count()

    assert run(scenario) == 0


def test_savepoint_undoes_only_the_failed_statement(run):
    async def scenario():
        async def write(client):
            await client.query("INSERT INTO email_preference (email, delivery) VALUES ('a@test.example', 'summary')")

            with pytest.raises(UniqueViolation):
                async with client.savepoint():
                    await client.query(
                        "INSERT INTO email_preference (email, delivery) VALUES ('a@test.example', 'immediate')",
                    )

            await client.query("INSERT INTO email_preference (email, delivery) VALUES ('b@test.example', 'summary')")

        await with_transaction(write)

        return (await query("SELECT email, delivery FROM email_preference ORDER BY email")).rows

    assert run(scenario) == [
        {"email": "a@test.example", "delivery": "summary"},
        {"email": "b@test.example", "delivery": "summary"},
    ]


def test_team_save_that_fails_partway_leaves_no_review_behind(run):
    async def scenario():
        cast = await make_cast()

        with pytest.raises(Exception):
            await save_fet_team(
                review_id=None,
                faculty_id=cast.candidate,
                review_type="not_a_review_type",
                due_date="2027-03-01",
                lead_id=cast.lead,
                member_ids=[cast.lead, cast.member_a],
                faculty_actor_id=None,
                staff_actor_id=cast.admin,
                is_create=False,
            )

        reviews = await query("SELECT COUNT(*) AS count FROM review")
        assignments = await query("SELECT COUNT(*) AS count FROM fac_review")

        return reviews.rows[0]["count"], assignments.rows[0]["count"]

    assert run(scenario) == (0, 0)


def test_advisory_lock_lets_only_one_session_hold_it(run):
    async def scenario():
        other = await open_test_connection()

        try:
            async with try_advisory_lock(LOCK_KEY) as is_locked:
                while_held = (await (await other.execute("SELECT pg_try_advisory_lock(%s) AS ok", [LOCK_KEY])).fetchone())

            after_release = (await (await other.execute("SELECT pg_try_advisory_lock(%s) AS ok", [LOCK_KEY])).fetchone())
            await other.execute("SELECT pg_advisory_unlock(%s)", [LOCK_KEY])
        finally:
            await other.close()

        return is_locked, while_held, after_release

    is_locked, while_held, after_release = run(scenario)

    assert is_locked is True
    assert while_held == {"ok": False}
    assert after_release == {"ok": True}
