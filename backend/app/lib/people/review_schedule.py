"""The semester each review falls in. Interim and Tenure follow the tenure clock in
app.lib.people.review_clock (4th and 10th semesters, moved earlier by a tenure reduction).
Advancement is counted from the last rank awarded date (the hire date when there is none) and
depends on rank: Instructor the 4th semester in rank, Assistant Professor the 10th (the fall after
if already tenured), and Associate Professor the fall after 16 semesters with a terminal degree
or 20 without. Each function returns (calendar_year, term) or None.
"""

from app.lib.js_values import as_date
from app.lib.people.ranks import ASSISTANT_PROFESSOR, ASSOCIATE_PROFESSOR, INSTRUCTOR, clean_rank
from app.lib.people.review_clock import INTERIM_SEMESTER, TENURE_SEMESTER, reduced_semester, review_semester_term
from app.lib.people.tenure_status import TENURED, is_tenure_track
from app.lib.semester_sequence import semesters_from

INSTRUCTOR_SEMESTERS = 4
ASSISTANT_SEMESTERS = 10
ASSOCIATE_WITH_TERMINAL = 16
ASSOCIATE_WITHOUT_TERMINAL = 20


def _date(value):
    return as_date(value) if value else None


def nth_semester(start, number):
    for index, semester in enumerate(semesters_from(start), start=1):
        if index == number:
            return semester

    return None


def fall_after(start, completed_count):
    semester = nth_semester(start, completed_count)

    if semester is None:
        return None

    year, term = semester

    return (year if term == "spring" else year + 1), "fall"


def _clock_semester(person, number):
    """(calendar_year, term) of a tenure clock semester, after any tenure reduction."""
    if not is_tenure_track(person.get("tenureStatus")):
        return None

    term = review_semester_term(person.get("employmentStart"), number, person.get("tenureReduction"))

    if term is None:
        return None

    academic_year, name = term

    return (academic_year if name == "fall" else academic_year + 1), name


def interim_semester(person):
    """None once an Interim exists, or when a reduction leaves no semester before Tenure."""
    reduction = person.get("tenureReduction")

    if person.get("hasInterimReview"):
        return None

    if reduced_semester(INTERIM_SEMESTER, reduction) >= reduced_semester(TENURE_SEMESTER, reduction):
        return None

    return _clock_semester(person, INTERIM_SEMESTER)


def tenure_semester(person):
    return _clock_semester(person, TENURE_SEMESTER)


def advancement_semester(person):
    rank = clean_rank(person.get("rank"))
    start = _date(person.get("rankStartedOn")) or _date(person.get("employmentStart"))

    if not start:
        return None

    if rank == INSTRUCTOR:
        return nth_semester(start, INSTRUCTOR_SEMESTERS)

    if rank == ASSISTANT_PROFESSOR:
        if person.get("tenureStatus") == TENURED:
            return fall_after(start, ASSISTANT_SEMESTERS)

        return nth_semester(start, ASSISTANT_SEMESTERS)

    if rank == ASSOCIATE_PROFESSOR:
        required = ASSOCIATE_WITH_TERMINAL if person.get("hasTerminalDegree") else ASSOCIATE_WITHOUT_TERMINAL

        return fall_after(start, required)

    return None
