"""What a reader outside the FET may see of a review.

The candidate, the chair and dean, and the A&T, Provost, President and Board never see FET drafts.
Observations and the group comprehensive review show once submitted. The recommendation letter,
dissent letters and additional comprehensive reviews wait until the FET lead sends the letter.
Admins and the FET see every FET draft. The A&T letter is separate: A&T and admins can read it
while it is edited, the Provost and President only after the packet is sent, and nobody else.
Each member's agree/disagree stays visible to everyone.
"""

from app.lib.fet_forms.recommendation_letter import empty_letter_shell

CANDIDATE = "candidate"
OFFICE = "office"
STAFF = "staff"

# Each office has its own "sent to" flag; staff read the letter once it has gone out at all.
OFFICE_RELEASE_FLAGS = {
    "department_chair": ("lor_sent_chair", "lorSentChair"),
    "division_dean": ("lor_sent_dean", "lorSentDean"),
}
CANDIDATE_RELEASE_FLAG = ("lor_sent_candidate", "lorSentCandidate")
STAFF_RELEASE_FLAG = ("lor_sent_at", "lorSentAt")
STAFF_VIEWER_ROLES = frozenset(("atc", "provost", "president", "board_of_trustees"))


def is_candidate_viewer(acting, candidate_id):
    viewer_id = acting.get("faculty_id") if acting else None

    if viewer_id is None or candidate_id is None:
        return False

    return int(viewer_id) == int(candidate_id)


def _viewer(kind, acting, release_flag):
    return {
        "kind": kind,
        "faculty_id": acting.get("faculty_id"),
        "role_name": acting.get("role_name"),
        "release_flag": release_flag,
    }


def review_viewer(acting, candidate_id):
    """The reader the draft rules apply to, or None for admins and the FET. The A&T letter is filtered apart from this."""
    if is_candidate_viewer(acting, candidate_id):
        return _viewer(CANDIDATE, acting, CANDIDATE_RELEASE_FLAG)

    if not acting or acting.get("is_admin"):
        return None

    role_name = acting.get("role_name")

    if role_name in OFFICE_RELEASE_FLAGS:
        return _viewer(OFFICE, acting, OFFICE_RELEASE_FLAGS[role_name])

    if role_name in STAFF_VIEWER_ROLES:
        return _viewer(STAFF, acting, STAFF_RELEASE_FLAG)

    return None


def is_letter_released(record, viewer):
    if not record or not viewer:
        return False

    return any(bool(record.get(key)) for key in viewer["release_flag"])


def _is_submitted(item):
    return bool(item) and item.get("status") == "submitted"


def submitted_observations(rows):
    return [row for row in rows if _is_submitted(row)]


def released_comprehensive(payload, is_released):
    record = payload.get("record")

    return {
        **payload,
        "record": record if _is_submitted(record) else None,
        "additionalReviews": [
            item
            for item in payload.get("additionalReviews") or []
            if is_released and _is_submitted(item)
        ],
    }


def released_letter(payload, is_released):
    if is_released:
        return payload

    return {
        **payload,
        **empty_letter_shell(),
        "dissentLetters": [],
    }


def is_synopsis_visible(role_name, is_admin, is_candidate, is_forwarded):
    """A&T and admins read the letter while it is edited. The Provost and President read it after it is sent."""
    if is_candidate:
        return False

    if is_admin or role_name == "atc":
        return True

    if role_name in ("provost", "president"):
        return bool(is_forwarded)

    return False


def is_synopsis_file_visible(links, acting, candidate_id):
    synopsis_links = [link for link in links if link.get("kind") == "synopsis"]

    if not synopsis_links:
        return True

    role_name = acting.get("role_name") if acting else ""
    is_admin = bool(acting and acting.get("is_admin"))
    is_candidate = is_candidate_viewer(acting, candidate_id)

    return all(
        is_synopsis_visible(role_name, is_admin, is_candidate, link.get("at_forward"))
        for link in synopsis_links
    )


def _is_response_visible(link, viewer, is_own):
    if is_own:
        return True

    if not link.get("is_submitted"):
        return False

    return viewer["kind"] != CANDIDATE or not link.get("is_superseded")


def _is_link_visible(link, viewer):
    kind = link.get("kind")
    is_released = is_letter_released(link, viewer)

    if kind in ("observation", "observation_evidence", "comprehensive_group"):
        return bool(link.get("is_submitted"))

    if kind == "comprehensive_additional":
        return bool(link.get("is_submitted")) and is_released

    if kind in ("letter", "dissent"):
        return is_released

    is_own = is_candidate_viewer({"faculty_id": link.get("author_id")}, viewer["faculty_id"])

    if kind == "response":
        return _is_response_visible(link, viewer, is_own)

    if kind == "synopsis":
        return is_synopsis_visible(
            viewer.get("role_name"),
            False,
            viewer["kind"] == CANDIDATE,
            link.get("at_forward"),
        )

    if viewer["kind"] != CANDIDATE:
        return True

    return is_own


def is_doc_visible_to_viewer(links, viewer):
    """links: every review record the doc belongs to. A doc tied to no review is the candidate's own dossier material.
    A response file can sit on several versions of one response; it shows when any of them may be seen."""
    response_links = [link for link in links if link.get("kind") == "response"]
    other_links = [link for link in links if link.get("kind") != "response"]

    if response_links and not any(_is_link_visible(link, viewer) for link in response_links):
        return False

    return all(_is_link_visible(link, viewer) for link in other_links)


def visible_docs(docs, links_by_doc, viewer):
    return [
        doc
        for doc in docs
        if is_doc_visible_to_viewer(links_by_doc.get(doc.get("id"), []), viewer)
    ]
