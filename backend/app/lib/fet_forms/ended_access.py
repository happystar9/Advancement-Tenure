"""Guidance for when an FET member whose access window has ended is still holding up the team.
A member with ended access still counts as required but cannot mark, so an admin has to step in."""

DECIDED_STATUSES = frozenset({"agreed", "disagreed"})

ENDED_ACCESS_HELP = "Ask an admin to extend it or remove them from the team."

ACCESS_ENDED_MESSAGE = "Your access to this review has ended. Ask an admin to extend it."


def _join_names(names):
    if len(names) <= 2:
        return " and ".join(names)

    return f"{', '.join(names[:-1])}, and {names[-1]}"


def ended_access_pending_names(members):
    """Names of members (agreement or acknowledgment DTOs) who have not marked and whose access has ended."""
    return [
        member.get("name") or "An FET member"
        for member in members or []
        if member.get("isAccessEnded") and member.get("status") not in DECIDED_STATUSES
    ]


def ended_access_note(members):
    """'Waiting on Jane Doe, whose access has ended. Ask an admin ...', or '' when no pending member's access has ended."""
    names = ended_access_pending_names(members)

    if not names:
        return ""

    return f"Waiting on {_join_names(names)}, whose access has ended. {ENDED_ACCESS_HELP}"


def members_pending_message(message, members):
    """The 409 message for an unfinished agree/acknowledge step, naming any pending members whose access has ended."""
    note = ended_access_note(members)

    return f"{message}. {note}" if note else message
