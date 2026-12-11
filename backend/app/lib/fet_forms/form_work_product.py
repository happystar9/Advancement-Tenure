from app.errors import HttpError
from app.lib.js_values import to_iso_timestamp


def assert_is_draft(row):
    if row and row.get("status") == "submitted":
        raise HttpError(409, "Already submitted")


def apply_draft_write(row, write):
    assert_is_draft(row)

    if write.get("source") == "form":
        return {
            "source": "form",
            "status": "draft",
            "payload": write.get("payload"),
            "docId": None,
        }

    return {
        "source": "file",
        "status": "draft",
        "payload": None,
        "docId": write.get("docId"),
    }


def to_work_product_dto(row, extras=None):
    if not row:
        return None

    return {
        "id": row.get("id"),
        "source": row.get("source"),
        "status": row.get("status"),
        "payload": row.get("payload") if row.get("source") == "form" else None,
        "docId": row.get("doc_id"),
        "updatedAt": to_iso_timestamp(row.get("updated_at")),
        **(extras or {}),
    }
