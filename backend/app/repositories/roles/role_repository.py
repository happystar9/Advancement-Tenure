from typing import Any

from pydantic import BaseModel

from app.db import query


class Role(BaseModel):
    id: Any
    name: Any
    isStaff: bool


def to_role(row):
    return Role(
        id=row["id"],
        name=row["name"],
        isStaff=bool(row["is_staff"]),
    ).model_dump()


async def find_all_roles():
    result = await query(
        "SELECT id, name, is_staff FROM role ORDER BY name"
    )

    return [to_role(row) for row in result.rows]


async def find_role_by_name(name):
    if not name:
        return None

    result = await query(
        "SELECT id, name, is_staff FROM role WHERE name = $1",
        [name],
    )

    if len(result.rows) == 0:
        return None

    return to_role(result.rows[0])


async def find_role_id_by_name(name):
    role = await find_role_by_name(name)

    return role["id"] if role is not None else None
