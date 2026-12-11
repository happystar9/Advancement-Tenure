from datetime import date, datetime, timezone

from app.lib.js_values import parse_js_date
from app.lib.people.ranks import (
    ASSISTANT_PROFESSOR,
    INSTRUCTOR,
    NEXT_RANK,
    PROFESSOR,
    clean_rank,
)
from app.lib.people.review_schedule import (
    ASSISTANT_SEMESTERS,
    ASSOCIATE_WITH_TERMINAL as PROFESSOR_WITH_TERMINAL,
    ASSOCIATE_WITHOUT_TERMINAL as PROFESSOR_WITHOUT_TERMINAL,
    advancement_semester,
)
from app.lib.people.tenure_status import is_tenured
from app.lib.semester_sequence import (
    fall_starts_on,
    previous_semester,
    semester_dates,
    semesters_from,
    term_label,
)

APPLICATION_LIMIT = 2
APPLICATION_WINDOW_YEARS = 4


def _as_date(value):
    if isinstance(value, datetime):
        parsed = parse_js_date(value)

        return parsed.date() if parsed else None

    if isinstance(value, date):
        return value

    parsed = parse_js_date(value)

    return parsed.date() if parsed else None


def _today(today):
    if today is None:
        return datetime.now(timezone.utc).date()

    return _as_date(today) or datetime.now(timezone.utc).date()


def _advancement_window(person, semesters):
    """The advancement semester from the review schedule, and the semester before it, when opt-in opens."""
    semester = advancement_semester(person)

    if semester is None:
        return None

    year, term = semester
    open_year, open_term = previous_semester(year, term)
    review_begin, review_end = semester_dates(semesters, year, term)

    return {
        "opensOn": semester_dates(semesters, open_year, open_term)[0],
        "openLabel": term_label(open_year, open_term),
        "reviewBegin": review_begin,
        "reviewEnd": review_end,
        "reviewLabel": term_label(year, term),
    }


def _completed_semesters(start, today, semesters):
    count = 0

    for year, term in semesters_from(start):
        _, end = semester_dates(semesters, year, term)

        if end > today:
            break

        count += 1

    return count


def _in_fall(today, semesters):
    begin, end = semester_dates(semesters, today.year, "fall")

    return begin <= today <= end


def _application_dates(values):
    dates = []

    for value in values or []:
        parsed = _as_date(value)

        if parsed is not None:
            dates.append(parsed)

    return dates


def _result(**fields):
    payload = {
        "isEligible": False,
        "isHighestRank": False,
        "status": "unavailable",
        "targetRank": None,
        "targetRankLabel": None,
        "currentRankLabel": "",
        "eligibleOn": None,
        "message": "",
        "reason": None,
    }
    payload.update(fields)

    return payload


def _instructor_blocker(window, today, semesters):
    """Apply in the semester before interim. The review itself is too late."""
    if today < window["opensOn"]:
        return window["opensOn"], f"{window['openLabel']}, before your interim review"

    if today < window["reviewBegin"]:
        return None, None

    review_end = window["reviewEnd"]

    if today <= review_end:
        next_year = review_end.year if review_end.month < 8 else review_end.year + 1

        return fall_starts_on(semesters, next_year), f"Fall {next_year}"

    if _in_fall(today, semesters):
        return None, None

    next_year = today.year if today.month < 8 else today.year + 1

    return fall_starts_on(semesters, next_year), f"Fall {next_year}"


def _semester_blocker(rank, window, today, semesters):
    if rank == INSTRUCTOR:
        return _instructor_blocker(window, today, semesters)

    if today < window["opensOn"]:
        return window["opensOn"], window["openLabel"]

    return None, None


def _later_blocker(blockers):
    pending = [item for item in blockers if item[0] is not None]

    if not pending:
        return None

    pending.sort(key=lambda item: item[0])

    return pending[-1]


def _advancement_rule(rank, is_tenured, has_terminal_degree):
    if rank == ASSISTANT_PROFESSOR and is_tenured:
        return f"Tenured Assistant Professors advance the fall after {ASSISTANT_SEMESTERS} semesters in rank."

    if rank == ASSISTANT_PROFESSOR:
        return f"Assistant Professors advance in their {ASSISTANT_SEMESTERS}th semester in rank."

    if has_terminal_degree:
        return (
            "Associate Professors with a terminal degree advance the fall after "
            f"{PROFESSOR_WITH_TERMINAL} semesters in rank."
        )

    return (
        "Associate Professors without a terminal degree advance the fall after "
        f"{PROFESSOR_WITHOUT_TERMINAL} semesters in rank."
    )


def _eligibility_reason(person, target_label, window, today, semesters):
    rank = clean_rank(person["rank"])

    if rank == INSTRUCTOR:
        if today < window["reviewBegin"]:
            return (
                f"Your interim review is {window['reviewLabel']}. "
                f"Apply for {target_label} before that review starts."
            )

        return (
            "Your interim review has passed. "
            f"You may apply again for {target_label} this fall."
        )

    completed = _completed_semesters(person["rankStartedOn"], today, semesters)
    rule = _advancement_rule(rank, is_tenured(person.get("tenureStatus")), person["hasTerminalDegree"])

    return (
        f"You have completed {completed} semesters as {rank}. {rule} "
        f"For you that is {window['reviewLabel']}, and you may opt in from {window['openLabel']}."
    )


def _waiting_message(kind, label):
    if kind == "once":
        return f"You already applied this year. You can apply again in {label}."

    if kind == "twice":
        return (
            f"You can apply again on {label}. "
            "Advancement applications are limited to twice in any four-year period."
        )

    return f"Eligible in {label}."


def _years_after(day, years):
    try:
        return day.replace(year=day.year + years)
    except ValueError:
        return day.replace(year=day.year + years, day=28)


def _day_label(day):
    return f"{day:%B} {day.day}, {day.year}"


def _rolling_window_blocker(dates, today):
    """Each application counts for four years from its start date."""
    recent = sorted(
        (item for item in dates if item <= today and _years_after(item, APPLICATION_WINDOW_YEARS) > today),
        reverse=True,
    )

    if len(recent) < APPLICATION_LIMIT:
        return None

    reopen = _years_after(recent[APPLICATION_LIMIT - 1], APPLICATION_WINDOW_YEARS)

    return reopen, "twice", _day_label(reopen)


def _frequency_blockers(application_dates, today):
    dates = _application_dates(application_dates)
    blockers = []

    if any(item.year == today.year for item in dates):
        blockers.append((date(today.year + 1, 1, 1), "once", str(today.year + 1)))

    rolling = _rolling_window_blocker(dates, today)

    if rolling is not None:
        blockers.append(rolling)

    return blockers


def advancement_eligibility(
    *,
    rank,
    rank_started_on=None,
    has_terminal_degree=False,
    tenure_status=None,
    wants_advancement=None,
    application_dates=None,
    today=None,
    semesters=None,
):
    """Opt-in opens one semester before the advancement semester the review schedule gives.
    semesters is the Banner calendar; years it does not list use fallback dates."""
    current = clean_rank(rank)
    label = current or "Unknown"
    target = NEXT_RANK.get(current)
    target_label = target
    current_day = _today(today)
    shared = {
        "targetRank": target,
        "targetRankLabel": target_label,
        "currentRankLabel": label,
    }

    if current == PROFESSOR:
        return _result(
            currentRankLabel=label,
            isHighestRank=True,
            message="You are at the rank of Professor, the highest academic rank.",
        )

    if target is None:
        return _result(
            currentRankLabel=label,
            message="This rank is not eligible for advancement.",
        )

    start = _as_date(rank_started_on)

    if start is None:
        return _result(
            **shared,
            message="A rank start date is needed before eligibility can be estimated.",
        )

    person = {
        "rank": current,
        "rankStartedOn": start,
        "tenureStatus": tenure_status,
        "hasTerminalDegree": bool(has_terminal_degree),
    }
    window = _advancement_window(person, semesters)

    if wants_advancement is True:
        return _result(
            status="pending",
            **shared,
            reason=_eligibility_reason(person, target_label, window, current_day, semesters),
            message="Application submitted. Waiting for a Faculty Evaluation Team to be assigned.",
        )

    semester_on, semester_label = _semester_blocker(current, window, current_day, semesters)
    blockers = []

    if semester_on is not None:
        blockers.append((semester_on, "semester", semester_label))

    blockers.extend(_frequency_blockers(application_dates, current_day))
    blocker = _later_blocker(blockers)

    if blocker is None:
        return _result(
            isEligible=True,
            status="eligible",
            **shared,
            reason=_eligibility_reason(person, target_label, window, current_day, semesters),
            message=f"You may apply for advancement to {target_label}.",
        )

    when, kind, when_label = blocker

    return _result(
        status="waiting",
        eligibleOn=when.isoformat(),
        **shared,
        message=_waiting_message(kind, when_label),
    )
