from datetime import datetime, timedelta, timezone

from app.lib.auth.office_scope import is_office_role, office_covers_owner
from app.repositories.people.faculty_repository import (
    find_faculty_by_id as find_person_by_id,
)

ACTION_PLAN_LABEL = "Action Plan for Faculty (Form E)"


def is_action_plan_office(role_name, viewer, owner):
    if not viewer or not owner or str(viewer.get("id")) == str(owner.get("id")):
        return False

    return office_covers_owner(viewer, owner, role_name)


async def can_add_action_plan(acting, faculty_id, category_label):
    if category_label != ACTION_PLAN_LABEL:
        return False

    if not is_office_role(acting.get("role_name")) or not acting.get("faculty_id"):
        return False

    viewer = await find_person_by_id(acting["faculty_id"])
    owner = await find_person_by_id(faculty_id)

    return is_action_plan_office(acting["role_name"], viewer, owner)


ACTION_PLAN_LIFETIME = timedelta(days=365)


def _as_utc(value):
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None

    if not isinstance(value, datetime):
        return None

    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def is_expired_action_plan(doc, action_plan_category_ids, now):
    if doc.get("categoryId") not in action_plan_category_ids:
        return False

    uploaded_at = _as_utc(doc.get("createdAt"))

    return uploaded_at is not None and now - uploaded_at >= ACTION_PLAN_LIFETIME


# Action Plan files leave the current dossier a year after upload; past reviews still show them.
def without_expired_action_plans(docs, category_rows, now=None):
    now = now or datetime.now(timezone.utc)
    plan_ids = {row["id"] for row in category_rows if row.get("label") == ACTION_PLAN_LABEL}

    return [doc for doc in docs if not is_expired_action_plan(doc, plan_ids, now)]
