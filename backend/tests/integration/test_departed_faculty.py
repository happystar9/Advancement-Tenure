"""SR-27 against the real schema: emails are unique ignoring case, and a faculty member
Banner stops sending can be marked as left, which ends their login, FET pool spot and email."""

import pytest
from psycopg.errors import UniqueViolation

from app.db import query
from app.errors import HttpError
from app.lib.auth.identity import LEFT_MESSAGE, identity_from_claims
from app.lib.banner import banner_sync
from app.lib.email.email_queue import REMINDER, queue_email
from app.repositories.banner.banner_conflict_repository import resolve_conflict
from app.repositories.people.faculty_pool_repository import find_faculty_pool
from tests.integration.factories import email_of, make_faculty, make_staff
from tests.integration.test_data_jobs import TEST_DEPARTMENT_CODE, banner_row, fake_banner

pytestmark = pytest.mark.integration


def test_a_faculty_email_differing_only_by_case_is_rejected(run):
    async def scenario():
        faculty_id = await make_faculty("Casey", "Case")
        row = (await query("SELECT banner_id, email FROM faculty WHERE id = $1", [faculty_id])).rows[0]

        with pytest.raises(UniqueViolation):
            await query(
                """INSERT INTO faculty (banner_id, first_name, last_name, email, role_id)
                   VALUES ($1, 'Casey', 'Case', $2, (SELECT id FROM role WHERE name = 'faculty_member'))""",
                [f"{row['banner_id']}X", row["email"].upper()],
            )

    run(scenario)


def test_a_staff_email_differing_only_by_case_is_rejected(run):
    async def scenario():
        staff_id = await make_staff("Sam", "Staff", "admin")
        email = await email_of("staff", staff_id)

        with pytest.raises(UniqueViolation):
            await query(
                """INSERT INTO staff (first_name, last_name, email, role_id)
                   VALUES ('Sam', 'Staff', $1, (SELECT id FROM role WHERE name = 'admin'))""",
                [email.upper()],
            )

    run(scenario)


async def _pull(monkeypatch, rows):
    fake_banner(monkeypatch, rows)

    return await banner_sync.pull_banner(banner_sync.MANUAL)


async def _departed_person(monkeypatch):
    """Someone a pull matched, then a later pull that no longer sends them."""
    await query(
        "INSERT INTO department_division (department_code, division) VALUES ($1, 'Science')",
        [TEST_DEPARTMENT_CODE],
    )
    faculty_id = await make_faculty("Dana", "Gone")
    person = (await query("SELECT banner_id, email FROM faculty WHERE id = $1", [faculty_id])).rows[0]
    stays = banner_row("STAY0001", "Stay", "Here", "stay.here@test.example", "Professor")

    await _pull(monkeypatch, [banner_row(person["banner_id"], "Dana", "Gone", person["email"], "Associate Professor"), stays])
    result = await _pull(monkeypatch, [stays])

    return faculty_id, person, result


def test_a_faculty_member_banner_stops_sending_is_flagged_not_changed(run, monkeypatch):
    async def scenario():
        faculty_id, _person, result = await _departed_person(monkeypatch)
        conflicts = await query(
            "SELECT kind, faculty_id FROM banner_conflict WHERE status = 'open' AND kind = 'departed'", [],
        )
        left_on = await query("SELECT left_on FROM faculty WHERE id = $1", [faculty_id])

        return faculty_id, result, conflicts.rows, left_on.rows[0]["left_on"]

    faculty_id, result, conflicts, left_on = run(scenario)

    assert result["departed"] == 1
    assert conflicts == [{"kind": "departed", "faculty_id": faculty_id}]
    assert left_on is None


def test_marking_someone_as_left_ends_their_login_pool_spot_and_email(run, monkeypatch):
    async def scenario():
        faculty_id, person, _result = await _departed_person(monkeypatch)
        admin_id = await make_staff("Ada", "Admin", "admin")
        conflict_id = (await query(
            "SELECT id FROM banner_conflict WHERE status = 'open' AND kind = 'departed' AND faculty_id = $1",
            [faculty_id],
        )).rows[0]["id"]

        await resolve_conflict(conflict_id, "mark_left", admin_id)

        left_on = (await query("SELECT left_on FROM faculty WHERE id = $1", [faculty_id])).rows[0]["left_on"]
        pool_ids = {member["id"] for member in await find_faculty_pool()}
        queued = await queue_email({
            "code": "R1", "kind": REMINDER, "recipient": {"email": person["email"]},
            "dedupeKey": "sr27", "subject": "Reminder", "content": {},
        })

        with pytest.raises(HttpError) as error:
            await identity_from_claims({"email": person["email"]})

        return faculty_id, left_on, pool_ids, queued, str(error.value)

    faculty_id, left_on, pool_ids, queued, login_error = run(scenario)

    assert left_on is not None
    assert faculty_id not in pool_ids
    assert queued is None
    assert login_error == LEFT_MESSAGE
