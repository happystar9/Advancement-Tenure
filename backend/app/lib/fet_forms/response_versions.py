"""Letter responses are versioned. A submitted response is never changed: editing it starts a new draft
version, and submitting that draft supersedes the old version, which stays on record."""

from app.lib.js_values import parse_js_date


def _author(row):
    return str(row.get("created_by_faculty_id"))


def current_versions(rows):
    """One live response per author: the submitted version while a newer draft is still being written."""
    has_submitted = {_author(row) for row in rows if row.get("is_submitted")}

    return [
        row
        for row in rows
        if row.get("is_submitted") or _author(row) not in has_submitted
    ]


def has_submitted_version(rows, actor_id):
    return any(row.get("is_submitted") and _author(row) == str(actor_id) for row in rows)


def is_earlier_letter_response(superseded_at, revised_at):
    """Revising the letter supersedes every response at that moment, so a response superseded at or
    before the last revision answered an earlier letter. One superseded later was replaced by a new version."""
    superseded = parse_js_date(superseded_at)
    revised = parse_js_date(revised_at)

    return bool(superseded and revised and superseded <= revised)


def is_unchanged_resubmit(draft, submitted, content):
    """Submitting again with no draft and the same text would only copy the submitted version."""
    return draft is None and submitted is not None and (submitted.get("content") or "") == content
