from typing import Any

from pydantic import BaseModel

from app.db import query
from app.lib.auth.office_scope import is_office_role
from app.lib.people.id_photo import id_photo_url
from app.lib.auth.roles import uses_review_assignment_role
from app.lib.table.review_eligibility import review_eligibility
from app.repositories.people.faculty_review_query import FACULTY_SQL, to_faculty
from app.repositories.people.tenure_reduction_sql import tenure_reduction_sql


def faculty_eligibility(person, semesters=None):
    return review_eligibility(person, semesters=semesters)


class FacultyViewer(BaseModel):
    id: Any
    firstName: Any
    lastName: Any
    department: Any
    division: Any
    roleName: Any
    officeName: Any = None
    tenureStatus: Any
    employeeClass: Any = None
    rank: Any = None
    trainingCompleted: Any = False
    employmentStart: Any = None
    rankStartedOn: Any = None
    hasTerminalDegree: Any = False
    wantsAdvancement: Any = None
    hasInterimReview: Any = False
    tenureReduction: Any = None
    photoUrl: Any = None
    leftOn: Any = None


def to_viewer(row):
    return FacultyViewer(
        id=row["id"],
        firstName=row["first_name"],
        lastName=row["last_name"],
        department=row["department"],
        division=row["division"],
        roleName=row["role_name"],
        officeName=row.get("office_name"),
        tenureStatus=row["tenure_status"],
        employeeClass=row.get("employee_class"),
        rank=row.get("rank"),
        trainingCompleted=bool(row.get("training_completed", False)),
        employmentStart=row.get("first_hire_date"),
        rankStartedOn=row.get("rank_started_on"),
        hasTerminalDegree=bool(row.get("has_terminal_degree")),
        wantsAdvancement=row.get("advancement_opt_in"),
        hasInterimReview=bool(row.get("has_interim_review")),
        tenureReduction=row.get("tenure_reduction"),
        photoUrl=id_photo_url(row.get("badger_id")),
        leftOn=row.get("left_on"),
    ).model_dump()


DOSSIER_TRAINING_SQL = """
COALESCE((
    SELECT d.training_completed
    FROM dossier d
    WHERE d.faculty_id = f.id
    ORDER BY d.created_date DESC, d.id DESC
    LIMIT 1
), FALSE) AS training_completed
"""

VIEWER_SELECT_SQL = f"""
SELECT f.id, f.first_name, f.last_name, f.department, f.division, f.tenure_status, f.employee_class,
       f.rank, f.first_hire_date, f.rank_started_on, f.has_terminal_degree, f.advancement_opt_in,
       f.badger_id, f.left_on,
       {tenure_reduction_sql()},
       {DOSSIER_TRAINING_SQL},
       role.name AS role_name,
       office.office AS office_name,
       COALESCE(interim_review.has_review, FALSE) AS has_interim_review
FROM faculty f
JOIN role ON role.id = f.role_id
LEFT JOIN LATERAL (
    SELECT fo.office
    FROM faculty_office fo
    WHERE fo.faculty_id = f.id
      AND fo.ended_on IS NULL
    LIMIT 1
) office ON TRUE
LEFT JOIN LATERAL (
    SELECT TRUE AS has_review
    FROM dossier d
    JOIN review rv ON rv.dossier_id = d.id
    JOIN review_type rt ON rt.id = rv.type_id
    WHERE d.faculty_id = f.id
      AND rt.type IN ('interim', 'advancement_+_interim')
    LIMIT 1
) interim_review ON TRUE
"""


async def find_faculty_by_id(id):
    if not id:
        return None

    result = await query(
        f"""{VIEWER_SELECT_SQL}
     WHERE f.id = $1""",
        [id],
    )

    if len(result.rows) == 0:
        return None

    return to_viewer(result.rows[0])


async def find_faculty_by_email(email):
    if not email:
        return None

    result = await query(
        f"""{VIEWER_SELECT_SQL}
     WHERE LOWER(f.email) = LOWER($1)""",
        [email],
    )

    if len(result.rows) == 0:
        return None

    return to_viewer(result.rows[0])


async def find_faculty_office_roles(faculty_id):
    if not faculty_id:
        return []

    result = await query(
        """SELECT office
     FROM faculty_office
     WHERE faculty_id = $1
       AND ended_on IS NULL""",
        [faculty_id],
    )

    return [row["office"] for row in result.rows if row.get("office")]


async def find_faculty_assignment_roles(faculty_id):
    if not faculty_id:
        return []

    result = await query(
        """SELECT DISTINCT role.name AS name
     FROM fac_review
     JOIN role ON role.id = fac_review.role_id
     WHERE fac_review.fac_id = $1
       AND role.name IN ('fet_lead', 'fet_member')
       AND fac_review.removed_at IS NULL
       AND fac_review.access_ends_at > NOW()""",
        [faculty_id],
    )

    return [row["name"] for row in result.rows if row.get("name")]


async def find_faculty_by_role_name(role_name):
    if uses_review_assignment_role(role_name):
        return await find_faculty_by_review_role(role_name)

    if is_office_role(role_name):
        return await find_faculty_by_office(role_name)

    result = await query(
        f"""{VIEWER_SELECT_SQL}
     WHERE role.name = $1
     ORDER BY f.last_name, f.first_name""",
        [role_name],
    )

    return [to_viewer(row) for row in result.rows]


async def find_faculty_by_office(office_name):
    result = await query(
        f"""SELECT f.id, f.first_name, f.last_name, f.department, f.division, f.tenure_status, f.rank,
                {DOSSIER_TRAINING_SQL},
                fo.office AS role_name,
                fo.office AS office_name
     FROM faculty f
     JOIN faculty_office fo ON fo.faculty_id = f.id
       AND fo.ended_on IS NULL
       AND fo.office = $1
     ORDER BY f.last_name, f.first_name""",
        [office_name],
    )

    return [to_viewer(row) for row in result.rows]


async def find_faculty_by_review_role(role_name):
    result = await query(
        """SELECT f.id, f.first_name, f.last_name, f.department, f.division, f.tenure_status, assignment.name AS role_name,
                NULL AS office_name
     FROM faculty f
     JOIN role assignment ON assignment.name = $1
     WHERE EXISTS (
         SELECT 1
         FROM fac_review
         WHERE fac_review.fac_id = f.id
           AND fac_review.role_id = assignment.id
           AND fac_review.removed_at IS NULL
     )
     ORDER BY f.last_name, f.first_name""",
        [role_name],
    )

    return [to_viewer(row) for row in result.rows]


async def find_all_faculty():
    result = await query(
        f"""{FACULTY_SQL}
     ORDER BY f.last_name, f.first_name"""
    )

    return [to_faculty(row) for row in result.rows]


async def find_faculty_for_eligibility(faculty_id):
    result = await query(f"{FACULTY_SQL}\n     WHERE f.id = $1", [faculty_id])

    return to_faculty(result.rows[0]) if result.rows else None


def with_acting_role(viewer, role_name):
    if not viewer or not role_name:
        return viewer

    return {**viewer, "roleName": role_name}
