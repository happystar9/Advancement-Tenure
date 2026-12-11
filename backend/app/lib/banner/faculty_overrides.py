import re
from datetime import date

from app.lib.people.ranks import RANKS
from app.lib.people.tenure_status import TENURE_STATUSES
from app.lib.table.table_format import person_name

TRACK_CHOICES = TENURE_STATUSES


def parse_track_body(body):
    """Returns ({faculty_id, tenure_status}, error) for a request to set a faculty member's track."""
    body = body if isinstance(body, dict) else {}
    faculty_id = body.get("facultyId")
    tenure_status = str(body.get("tenureStatus") or "").strip()

    if not isinstance(faculty_id, int) or isinstance(faculty_id, bool) or faculty_id <= 0:
        return None, "Send a facultyId"

    if tenure_status not in TRACK_CHOICES:
        return None, f"Track must be one of: {', '.join(TRACK_CHOICES)}"

    return {"faculty_id": faculty_id, "tenure_status": tenure_status}, None


def parse_track_overrides(body):
    """({conflict id: track} chosen for new people before they are added, error)."""
    raw = body.get("tracks") if isinstance(body, dict) else None

    if raw is None:
        return {}, None

    if not isinstance(raw, dict):
        return None, "tracks must map conflict ids to a track"

    tracks = {}

    for key, value in raw.items():
        text = str(value or "").strip()

        if not str(key).isdigit() or text not in TRACK_CHOICES:
            return None, f"Each track must be one of: {', '.join(TRACK_CHOICES)}"

        tracks[int(key)] = text

    return tracks, None


RANK_CHOICES = RANKS

OFFICE_LABELS = {"department_chair": "Chair", "division_dean": "Dean"}

ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _iso(value):
    return value.isoformat() if isinstance(value, date) else ""


def _parse_start_date(text, today):
    if not ISO_DATE.match(text):
        return None, "Send a rank start date as YYYY-MM-DD"

    try:
        parsed = date.fromisoformat(text)
    except ValueError:
        return None, "Send a rank start date as YYYY-MM-DD"

    if parsed > today:
        return None, "The rank start date cannot be in the future"

    return parsed, None


def missing_rank_view(row):
    """One reviewed faculty member missing a rank or rank start date, as the admin page reads it."""
    offices = sorted(row.get("offices") or [])

    return {
        "facultyId": row["id"],
        "bannerId": row.get("banner_id") or "",
        "personName": person_name(row.get("first_name"), row.get("last_name")),
        "email": row.get("email") or "",
        "department": row.get("department") or "",
        "division": row.get("division") or "",
        "tenureStatus": row.get("tenure_status") or "",
        "offices": [OFFICE_LABELS.get(office, office) for office in offices],
        "bannerJobTitle": row.get("banner_job_title") or "",
        "rank": (row.get("rank") or "").strip(),
        "rankStartedOn": _iso(row.get("rank_started_on")),
    }


def parse_rank_body(body, today=None):
    """Returns ({faculty_id, rank, rank_started_on}, error) for a request to set a missing rank."""
    body = body if isinstance(body, dict) else {}
    faculty_id = body.get("facultyId")
    rank = str(body.get("rank") or "").strip()

    if not isinstance(faculty_id, int) or isinstance(faculty_id, bool) or faculty_id <= 0:
        return None, "Send a facultyId"

    if rank not in RANK_CHOICES:
        return None, f"Rank must be one of: {', '.join(RANK_CHOICES)}"

    started_on, error = _parse_start_date(str(body.get("rankStartedOn") or "").strip(), today or date.today())

    if error:
        return None, error

    return {"faculty_id": faculty_id, "rank": rank, "rank_started_on": started_on}, None
