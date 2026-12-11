"""Where each email button goes. A link opens the app's /open page, which switches the person
to the right role (and review, for the FET) and then shows the page the button names."""

from app.lib.email.email_links import app_url

CANDIDATE_ROLE = "faculty_member"
CHAIR_ROLE = "department_chair"
DEAN_ROLE = "division_dean"
ADMIN_ROLE = "admin"
ATC_ROLE = "atc"
OFFICE_ROLE_BY_TITLE = {"department chair": CHAIR_ROLE, "division dean": DEAN_ROLE}

CANDIDATE_DOSSIER = "/home"
CANDIDATE_LETTER = "/home?view=fet-letter"
CANDIDATE_TIMELINE = "/facultylandingpage?overview=timeline"
CANDIDATE_DASHBOARD = "/facultylandingpage"

FET_OVERVIEW = "/home"
FET_DOSSIER = "/review-faculty"
FET_LETTER = "/home?view=letter"
FET_COMPREHENSIVE = "/comprehensive-review"
FET_OBSERVATION = "/course-observations"
FET_PACKET = "/home?view=packet"

OFFICE_LETTERS = "/home?view=letters&scope=needs-action"

ADMIN_DOSSIERS = "/home?view=dossiers"
ADMIN_FORWARDING = "/home?view=forwarding"
ADMIN_FET_PROGRESS = "/home?view=fet-progress"

ROLE_HOME = "/home"


def open_url(role, path, review_id=None):
    params = {"as": role, "to": path}

    if review_id:
        params["review"] = review_id

    return app_url("/open", params)


def link(label, role, path, review_id=None):
    return {"label": label, "url": open_url(role, path, review_id)}


def candidate_link(label, path):
    return link(label, CANDIDATE_ROLE, path)


def fet_link(label, member, review_id, path):
    """FET pages need the member's own role on this team and the review."""
    return link(label, "fet_lead" if member.get("isLead") else "fet_member", path, review_id)


def office_link(label, title, path):
    return link(label, OFFICE_ROLE_BY_TITLE[title], path)


def faculty_progress(candidate_id):
    """A chair's or dean's page for one candidate's review."""
    return f"/home?view=faculty-progress&faculty={candidate_id}"


def team_progress(review_id):
    """The dean's and Academic Affairs' progress page for one FET."""
    return f"/home?view=fet-team-progress&team={review_id}"
