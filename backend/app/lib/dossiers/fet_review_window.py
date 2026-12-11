from app.lib.auth.acting import acting_from_request
from app.lib.auth.roles import FET_ROLES
from app.lib.dossiers.dossier_categories import READONLY_LABELS
from app.lib.js_values import as_date
from app.lib.review_types import FET_REVIEW_TYPES

PAST_DOSSIER_MESSAGE = "FET members only see materials from the last A&T review to now"


def is_acting_as_fet(req):
    return acting_from_request(req)["role_name"] in FET_ROLES


def last_review_start(reviews):
    """Start of the A&T review before the latest one; FET members see materials from then to now.

    An A&T review is the whole process (interim, tenure, or advancement), so annual reviews never
    set the window. With no earlier A&T review there is no limit.
    """
    starts = [
        as_date(review.get("date_started"))
        for review in reviews
        if review.get("type") in FET_REVIEW_TYPES
    ]
    dated = sorted((start for start in starts if start), reverse=True)

    return dated[1] if len(dated) > 1 else None


def is_since(value, start):
    if start is None:
        return True

    day = as_date(value)

    return day is not None and day >= start


def _carried_category_ids(category_rows):
    return {row["id"] for row in category_rows if row["label"] in READONLY_LABELS}


def within_fet_window(docs, reviews, category_rows):
    """The dossier docs and reviews a FET member may see.

    MOUs/LOAs, action plans, and annual evaluations (including annual reviews done in the app) carry
    across reviews on purpose, so they stay whatever their date.
    """
    start = last_review_start(reviews)
    carried_ids = _carried_category_ids(category_rows)

    return (
        [doc for doc in docs if doc.get("categoryId") in carried_ids or is_since(doc.get("createdAt"), start)],
        [review for review in reviews if review.get("type") == "annual" or is_since(review.get("date_started"), start)],
    )
