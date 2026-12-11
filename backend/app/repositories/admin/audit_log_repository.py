from typing import Any

from pydantic import BaseModel

from app.db import query
from app.repositories.row_values import prop


class AuditLog(BaseModel):
    id: Any
    staffId: Any
    facultyId: Any
    personName: Any
    roleName: Any
    action: Any
    tableName: Any
    rowId: Any
    summary: Any
    details: Any
    isUnusual: Any
    unusualReasons: Any
    createdAt: Any


def to_audit_log(row):
    return AuditLog(
        id=row["id"],
        staffId=row["staff_id"],
        facultyId=row["faculty_id"],
        personName=row["person_name"],
        roleName=row["role_name"],
        action=row["action"],
        tableName=row["table_name"],
        rowId=row["row_id"],
        summary=row["summary"],
        details=row["details"],
        isUnusual=row["is_unusual"],
        unusualReasons=row["unusual_reasons"],
        createdAt=row["created_at"],
    ).model_dump()


SELECT_AUDIT_LOGS = """SELECT
       audit_logs.id,
       audit_logs.staff_id,
       audit_logs.faculty_id,
       audit_logs.person_name,
       audit_logs.action,
       audit_logs.table_name,
       audit_logs.row_id,
       audit_logs.summary,
       audit_logs.details,
       audit_logs.is_unusual,
       audit_logs.unusual_reasons,
       audit_logs.created_at,
       role.name AS role_name
     FROM audit_logs
     LEFT JOIN role ON role.id = audit_logs.role_id"""


async def find_audit_logs(where, params, limit, offset):
    next_index = len(params) + 1
    result = await query(
        f"""{SELECT_AUDIT_LOGS}
     WHERE {where}
     ORDER BY audit_logs.created_at DESC, audit_logs.id DESC
     LIMIT ${next_index} OFFSET ${next_index + 1}""",
        [*params, limit, offset],
    )

    return [to_audit_log(row) for row in result.rows]


async def count_audit_summary(today_start, week_start):
    result = await query(
        """SELECT
       COUNT(*) FILTER (WHERE created_at >= $1) AS today,
       COUNT(*) AS week,
       COUNT(*) FILTER (WHERE is_unusual) AS unusual
     FROM audit_logs
     WHERE action <> 'view' AND created_at >= $2""",
        [today_start, week_start],
    )
    reason_result = await query(
        """SELECT reason, COUNT(*) AS total
     FROM audit_logs, unnest(audit_logs.unusual_reasons) AS reason
     WHERE audit_logs.action <> 'view' AND audit_logs.created_at >= $1
     GROUP BY reason""",
        [week_start],
    )
    row = result.rows[0]

    return {
        "today": row["today"],
        "week": row["week"],
        "unusual": row["unusual"],
        "reasons": {item["reason"]: item["total"] for item in reason_result.rows},
    }


async def insert_audit_log(entry):
    result = await query(
        """INSERT INTO audit_logs (
        staff_id,
        faculty_id,
        role_id,
        person_name,
        action,
        table_name,
        row_id,
        summary,
        details,
        is_unusual,
        unusual_reasons
     )
     VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
     RETURNING id""",
        [
            prop(entry, "staffId"),
            prop(entry, "facultyId"),
            prop(entry, "roleId"),
            prop(entry, "personName"),
            prop(entry, "action"),
            prop(entry, "tableName"),
            prop(entry, "rowId"),
            prop(entry, "summary"),
            prop(entry, "details"),
            prop(entry, "isUnusual"),
            prop(entry, "unusualReasons") or [],
        ],
    )

    return result.rows[0]
