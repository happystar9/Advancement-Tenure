from app.handlers.table.table_viewer import load_table_viewer
from app.lib.auth.acting import acting_from_request
from app.lib.table.table_filters import apply_table_filters, apply_viewer_scope, without_viewer
from app.lib.table.table_format import without_mou_files
from app.lib.table.table_rows import to_faculty_table_row
from app.lib.table.table_status import without_adjuncts, without_non_faculty
from app.repositories.academic_terms import load_academic_semesters
from app.repositories.people.faculty_pool_repository import find_faculty_pool
from app.repositories.people.faculty_repository import find_all_faculty
from app.repositories.review_folder_grants import open_review_faculty_ids

FACULTY_FILTER = {
    "searchKeys": [
        "name",
        "email",
        "badgerId",
        "rank",
        "department",
        "division",
        "track",
        "reviewType",
        "reviewTypeLabel",
        "due",
        "status",
        "atStatus",
        "queue",
    ],
    "selectKeys": ["department", "division", "rank", "track", "trackGroup", "reviewType"],
}


async def handle_get_faculty(req):
    if req.query.get("pool") == "true":
        people = await find_faculty_pool()

        return {"status": 200, "json": {"people": people}}

    acting = acting_from_request(req)
    viewer = await load_table_viewer(acting, open_review_faculty_ids)

    faculty = await find_all_faculty()

    if req.query.get("hideAdjuncts") == "true":
        faculty = without_adjuncts(faculty)

    if req.query.get("hideNonFaculty") == "true":
        faculty = without_non_faculty(faculty)

    semesters = await load_academic_semesters() if faculty else []
    rows = apply_viewer_scope(
        [to_faculty_table_row(item, semesters) for item in faculty],
        viewer,
        "id",
    )

    if acting["role_name"] != "admin":
        rows = without_mou_files(rows)

    if req.query.get("excludeSelf") == "true":
        rows = without_viewer(rows, acting["faculty_id"], "id")

    return {"status": 200, "json": apply_table_filters(rows, req.query, FACULTY_FILTER)}
