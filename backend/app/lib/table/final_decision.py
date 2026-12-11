from app.lib.js_values import as_date
from app.lib.review_types import goes_to_board
from app.lib.school_zone import school_today


def _review_type(item):
    return item.get("reviewType") or item.get("type")


def _is_president_default(item):
    """Forwarding to the Provost starts the President at Recommend; that is not a decision until they record one."""
    return bool(item.get("atChangedAt")) and not item.get("presChangedAt")


def has_board_decision(item):
    return bool(item.get("isBotApprove")) or bool(item.get("botChangedAt"))


def is_turned_down(item):
    """The President or the Board recorded Don't Recommend. Either one ends the review."""
    is_president_denial = bool(item.get("presChangedAt")) and item.get("isPresApprove") is False
    is_board_denial = bool(item.get("botChangedAt")) and not item.get("isBotApprove")

    return is_president_denial or is_board_denial


def is_awaiting_board(item):
    """A Board-bound packet the President recommended, or that defaults to Recommend after an A&T Recommend.
    A President Don't Recommend ends the review instead of going to the Board."""
    return (
        bool(item.get("isAtForward"))
        and bool(item.get("isPresApprove"))
        and goes_to_board(_review_type(item))
        and not has_board_decision(item)
        and not item.get("endedEarlyAt")
    )


def _semester_end_after(day, semesters):
    """The end of the semester a date falls in. A date in a break counts toward the next semester."""
    for semester in sorted(semesters or [], key=lambda item: str(item.get("starts_on") or "")):
        ends_on = as_date(semester.get("ends_on"))

        if ends_on and day <= ends_on:
            return ends_on

    return None


def president_default_ends_on(item, semesters):
    """The last day the President can change an automatic Recommend: the end of the semester A&T forwarded in."""
    forwarded_on = as_date(item.get("atChangedAt") or "")

    return _semester_end_after(forwarded_on, semesters) if forwarded_on else None


def is_president_default_final(item, semesters, today=None):
    """The President's automatic Recommend becomes final once the semester A&T forwarded in has ended.
    Without a calendar for that date it stays open."""
    ends_on = president_default_ends_on(item, semesters)
    current = (as_date(today) if today else None) or school_today()

    return ends_on is not None and current > ends_on


def is_in_president_grace(item, semesters=(), today=None):
    """A review that stops at the President is recommended by default and the President can still change it."""
    if item.get("endedEarlyAt") or has_board_decision(item) or goes_to_board(_review_type(item)):
        return False

    if not item.get("isPresApprove") or not _is_president_default(item):
        return False

    return not is_president_default_final(item, semesters, today)


# The one rule for when a FET review is over. A Provost Don't Recommend is not final: the President
# still chooses after it. A President Don't Recommend is final, even on a Board-bound review. A Board-bound
# Recommend stays open until the Board decides. A review an admin ended early is finished too.
def has_final_decision(item, semesters=(), today=None):
    if item.get("endedEarlyAt") or has_board_decision(item):
        return True

    if is_awaiting_board(item):
        return False

    if item.get("presChangedAt"):
        return True

    if not item.get("isPresApprove"):
        return False

    if _is_president_default(item):
        return is_president_default_final(item, semesters, today)

    return True


def decision_fields(row):
    """has_final_decision's fields from a raw review row (snake_case columns)."""
    return {
        "reviewType": row.get("review_type") or row.get("type"),
        "endedEarlyAt": row.get("ended_early_at"),
        "isAtForward": row.get("at_forward"),
        "atChangedAt": row.get("at_changed_at"),
        "isPresApprove": row.get("pres_approve"),
        "presChangedAt": row.get("pres_changed_at"),
        "isBotApprove": row.get("bot_approve"),
        "botChangedAt": row.get("bot_changed_at"),
    }
