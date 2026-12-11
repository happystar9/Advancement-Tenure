from app.lib.auth.office_scope import is_office_role
from app.lib.docs.review_access_window import acting_needs_window
from app.lib.table.table_filters import table_viewer
from app.repositories.people.faculty_repository import find_faculty_by_id


async def load_table_viewer(acting, load_served_ids):
    """The person asking, with what apply_viewer_scope needs for their role.
    load_served_ids gives the ids of the rows a FET lead or member serves on inside their access window."""
    role_name = acting["role_name"]
    faculty = await find_faculty_by_id(acting["faculty_id"]) if is_office_role(role_name) else None
    served_ids = set()

    if acting_needs_window(role_name, acting["is_admin"]):
        served_ids = {str(item) for item in await load_served_ids(acting["faculty_id"], role_name)}

    return table_viewer(acting, faculty, served_ids)
