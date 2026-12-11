from typing import Any

from pydantic import BaseModel

from app.db import query
from app.lib.people.names import full_name
from app.lib.people.tenure_status import is_reviewed_faculty

OFFICE_NAME_SQL = """(
    SELECT fo.office FROM faculty_office fo
    WHERE fo.faculty_id = f.id AND fo.ended_on IS NULL
    LIMIT 1
) AS office_name"""

# A faculty member sits on the A&T committee when a staff account with their email holds the atc role.
IS_ATC_MEMBER_SQL = """EXISTS (
    SELECT 1 FROM staff s
    JOIN staff_role sr ON sr.staff_id = s.id AND sr.revoked_at IS NULL
    JOIN role r ON r.id = sr.role_id AND r.name = 'atc'
    WHERE LOWER(s.email) = LOWER(f.email)
) AS is_atc_member"""


class PoolMember(BaseModel):
    id: Any
    firstName: Any
    lastName: Any
    name: Any
    department: Any
    division: Any
    tenureStatus: Any
    rank: Any
    officeName: Any = None
    activeFetCount: int = 0
    isAtcMember: bool = False
    leftOn: Any = None


def to_pool_member(row):
    return PoolMember(
        id=row["id"],
        firstName=row["first_name"],
        lastName=row["last_name"],
        name=full_name(row["first_name"], row["last_name"]),
        department=row["department"],
        division=row["division"],
        tenureStatus=row["tenure_status"],
        rank=row["rank"],
        officeName=row.get("office_name"),
        activeFetCount=row.get("active_fet_count") or 0,
        isAtcMember=bool(row.get("is_atc_member")),
        leftOn=row.get("left_on"),
    ).model_dump()


POOL_SQL = f"""SELECT f.id, f.first_name, f.last_name, f.department, f.division, f.tenure_status, f.rank,
       COALESCE(teams.active_fet_count, 0) AS active_fet_count,
       {OFFICE_NAME_SQL},
       {IS_ATC_MEMBER_SQL}
     FROM faculty f
     LEFT JOIN (
       SELECT fr.fac_id, COUNT(DISTINCT fr.review_id) AS active_fet_count
       FROM fac_review fr
       JOIN role r ON r.id = fr.role_id
       JOIN review rv ON rv.id = fr.review_id
       WHERE r.name IN ('fet_lead', 'fet_member')
         AND fr.removed_at IS NULL
         AND rv.fet_forward IS NOT TRUE
       GROUP BY fr.fac_id
     ) teams ON teams.fac_id = f.id
     WHERE f.left_on IS NULL
     ORDER BY f.last_name, f.first_name"""


async def find_faculty_pool():
    """Tenure-line faculty, chairs and deans, with how many FET teams they sit on that
    have not forwarded to A&T. Adjuncts, others off the tenure line, and anyone who
    left the college are left out.
    """
    result = await query(POOL_SQL)

    members = [to_pool_member(row) for row in result.rows]

    return [member for member in members if is_reviewed_faculty(member)]


async def find_faculty_records_by_ids(ids):
    if len(ids) == 0:
        return []

    result = await query(
        f"""SELECT f.id, f.first_name, f.last_name, f.department, f.division, f.tenure_status, f.rank,
            f.left_on,
            {OFFICE_NAME_SQL},
            {IS_ATC_MEMBER_SQL}
     FROM faculty f
     WHERE f.id = ANY($1::int[])""",
        [ids],
    )

    return [to_pool_member(row) for row in result.rows]
