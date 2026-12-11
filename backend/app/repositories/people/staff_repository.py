from typing import Any

from pydantic import BaseModel

from app.db import query
from app.lib.auth.roles import ordered_roles


class Staff(BaseModel):
    id: Any
    firstName: Any
    lastName: Any
    email: Any
    roleName: Any
    roleNames: list


STAFF_SELECT = """SELECT s.id, s.first_name, s.last_name, s.email,
       COALESCE(roles.names, ARRAY[]::text[]) AS role_names
FROM staff s
LEFT JOIN LATERAL (
    SELECT ARRAY_AGG(r.name::text) AS names
    FROM staff_role sr
    JOIN role r ON r.id = sr.role_id
    WHERE sr.staff_id = s.id
      AND sr.revoked_at IS NULL
) roles ON TRUE"""


def to_staff(row):
    role_names = ordered_roles(row["role_names"] or [])

    return Staff(
        id=row["id"],
        firstName=row["first_name"],
        lastName=row["last_name"],
        email=row["email"],
        roleName=role_names[0] if role_names else None,
        roleNames=role_names,
    ).model_dump()


async def find_staff_by_email(email):
    if not email:
        return None

    result = await query(f"{STAFF_SELECT} WHERE LOWER(s.email) = LOWER($1)", [email])

    if len(result.rows) == 0:
        return None

    return to_staff(result.rows[0])


async def find_staff_by_id(id):
    if not id:
        return None

    result = await query(f"{STAFF_SELECT} WHERE s.id = $1", [id])

    if len(result.rows) == 0:
        return None

    return to_staff(result.rows[0])


async def find_staff_by_role_name(role_name):
    result = await query(
        f"""{STAFF_SELECT}
     WHERE $1 = ANY(roles.names)
     ORDER BY s.last_name, s.first_name""",
        [role_name],
    )

    return [{**to_staff(row), "roleName": role_name} for row in result.rows]
