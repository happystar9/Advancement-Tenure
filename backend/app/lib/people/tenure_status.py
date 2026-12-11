TENURED = "Tenured"
ON_TRACK = "On Track"
INELIGIBLE = "Ineligible"


def is_tenured(tenure_status):
    return tenure_status == TENURED


def is_tenure_track(tenure_status):
    return tenure_status == ON_TRACK


TENURE_LINE_STATUSES = (TENURED, ON_TRACK)
TENURE_STATUSES = (TENURED, ON_TRACK, INELIGIBLE)


def is_tenure_line(tenure_status):
    return tenure_status in TENURE_LINE_STATUSES


def is_reviewed_faculty(person):
    """Tenure-line faculty, plus the chairs and deans Banner sends whatever their tenure
    status. Adjuncts (Ineligible) and faculty with no status are in the faculty table too.
    """
    return is_tenure_line(person.get("tenureStatus")) or bool(person.get("officeName"))
