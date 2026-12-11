import asyncio
from typing import Any

from pydantic import BaseModel

from app.db import query
from app.lib.auth.roles import ends_faculty, ordered_roles


class AdminPerson(BaseModel):
    id: Any
    kind: Any
    facultyId: Any
    staffId: Any
    firstName: Any
    lastName: Any
    email: Any
    department: Any
    division: Any
    rank: Any
    tenureStatus: Any
    roleName: Any
    roleNames: list


FACULTY_SQL = """SELECT f.id, f.first_name, f.last_name, f.email, f.department, f.division,
          f.rank, f.tenure_status,
          COALESCE(office.office, r.name) AS role_name,
          ARRAY_REMOVE(
              ARRAY[r.name::text]
              || COALESCE(offices.names, ARRAY[]::text[])
              || COALESCE(assignments.names, ARRAY[]::text[]),
              NULL
          ) AS role_names
   FROM faculty f
   JOIN role r ON r.id = f.role_id
   LEFT JOIN LATERAL (
       SELECT fo.office
       FROM faculty_office fo
       WHERE fo.faculty_id = f.id
         AND fo.ended_on IS NULL
       LIMIT 1
   ) office ON TRUE
   LEFT JOIN LATERAL (
       SELECT ARRAY_AGG(fo.office::text) AS names
       FROM faculty_office fo
       WHERE fo.faculty_id = f.id
         AND fo.ended_on IS NULL
   ) offices ON TRUE
   LEFT JOIN LATERAL (
       SELECT ARRAY_AGG(DISTINCT ar.name::text) AS names
       FROM fac_review fr
       JOIN role ar ON ar.id = fr.role_id
       WHERE fr.fac_id = f.id
         AND ar.name IN ('fet_lead', 'fet_member')
         AND fr.removed_at IS NULL
         AND fr.access_ends_at > NOW()
   ) assignments ON TRUE
   ORDER BY f.last_name, f.first_name"""

STAFF_SQL = """SELECT s.id, s.first_name, s.last_name, s.email,
          primary_role.name AS role_name,
          roles.names AS role_names
   FROM staff s
   JOIN LATERAL (
       SELECT r.name
       FROM staff_role sr
       JOIN role r ON r.id = sr.role_id
       WHERE sr.staff_id = s.id
         AND sr.revoked_at IS NULL
       ORDER BY r.name = 'admin', r.id
       LIMIT 1
   ) primary_role ON TRUE
   JOIN LATERAL (
       SELECT ARRAY_AGG(r.name::text) AS names
       FROM staff_role sr
       JOIN role r ON r.id = sr.role_id
       WHERE sr.staff_id = s.id
         AND sr.revoked_at IS NULL
   ) roles ON TRUE
   ORDER BY s.last_name, s.first_name"""


def _email_key(row):
    return (row.get("email") or "").strip().lower()


def _faculty_person(row, staff_row):
    staff_roles = list(staff_row["role_names"] or []) if staff_row else []

    return AdminPerson(
        id=row["id"],
        kind="faculty",
        facultyId=row["id"],
        staffId=staff_row["id"] if staff_row else None,
        firstName=row["first_name"],
        lastName=row["last_name"],
        email=row["email"],
        department=row.get("department") or "",
        division=row.get("division") or "",
        rank=row.get("rank") or "",
        tenureStatus=row.get("tenure_status"),
        roleName=row["role_name"],
        roleNames=ordered_roles([*(row["role_names"] or []), *staff_roles]),
    ).model_dump()


def _staff_person(row):
    return AdminPerson(
        id=row["id"],
        kind="staff",
        facultyId=None,
        staffId=row["id"],
        firstName=row["first_name"],
        lastName=row["last_name"],
        email=row["email"],
        department="",
        division="",
        rank="",
        tenureStatus=None,
        roleName=row["role_name"],
        roleNames=ordered_roles(row["role_names"] or []),
    ).model_dump()


# A faculty member and a staff account with the same email are one person, as at login.
# A President or Provost is administration only, so their faculty record is left out.
def merge_admin_people(faculty_rows, staff_rows):
    staff_by_email = {_email_key(row): row for row in staff_rows if _email_key(row)}
    ending_emails = {key for key, row in staff_by_email.items() if ends_faculty(row["role_names"])}
    kept_faculty = [row for row in faculty_rows if _email_key(row) not in ending_emails]
    faculty_emails = {_email_key(row) for row in kept_faculty if _email_key(row)}

    return [
        *[_faculty_person(row, staff_by_email.get(_email_key(row))) for row in kept_faculty],
        *[_staff_person(row) for row in staff_rows if _email_key(row) not in faculty_emails],
    ]


async def find_admin_people():
    faculty, staff = await asyncio.gather(query(FACULTY_SQL), query(STAFF_SQL))

    return merge_admin_people(faculty.rows, staff.rows)
