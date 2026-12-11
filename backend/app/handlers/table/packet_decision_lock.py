from app.errors import HttpError
from app.lib.table.final_decision import decision_fields, has_final_decision
from app.repositories.academic_terms import load_academic_semesters

FINAL_REVIEW_MESSAGE = "This review is final, so this decision can no longer be changed"

# Everything has_final_decision reads, for a query on review rv joined to review_type rt.
DECISION_COLUMNS_SQL = (
    "rt.type AS review_type, rv.ended_early_at, rv.at_changed_at, "
    "rv.pres_approve, rv.pres_changed_at, rv.bot_approve, rv.bot_changed_at"
)


def unchanged_since_check_sql(pres_changed_index):
    """An UPDATE guard: nothing that could make the review final changed after it was checked.
    The President's last choice is pinned to the value read, passed as parameter pres_changed_index."""
    return (
        "ended_early_at IS NULL AND bot_changed_at IS NULL AND bot_approve IS NOT TRUE "
        f"AND pres_changed_at IS NOT DISTINCT FROM ${pres_changed_index}"
    )


async def require_decision_open(current):
    """The Provost and President can change their choices only until the review is final."""
    if has_final_decision(decision_fields(current), await load_academic_semesters()):
        raise HttpError(409, FINAL_REVIEW_MESSAGE)
