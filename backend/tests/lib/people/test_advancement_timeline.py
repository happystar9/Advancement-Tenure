from datetime import date, datetime, timezone

from app.lib.people.advancement_timeline import advancement_timeline, rank_since_label

TODAY = date(2026, 10, 7)


def timeline(**changes):
    values = {
        "rank": "Associate Professor",
        "rank_started_on": date(2013, 8, 19),
        "status": "eligible",
        "today": TODAY,
    }
    values.update(changes)
    result = advancement_timeline(**values)

    assert result is not None

    return result


def test_eligible_after_this_falls_deadline_applies_next_fall():
    result = timeline()

    assert result == {
        "applyBy": "2027-08-27",
        "reviewTerm": "Fall 2027",
        "letterBy": "2027-10-08",
        "responsesBy": "2027-10-22",
        "reviewEndsOn": "2027-12-15",
        "committeeTerm": "Spring 2028",
        "isWithInterim": False,
    }


def test_eligible_before_this_falls_deadline_applies_this_fall():
    result = timeline(today=date(2026, 8, 20))

    assert result["applyBy"] == "2026-08-28"
    assert result["reviewTerm"] == "Fall 2026"
    assert result["committeeTerm"] == "Spring 2027"


def test_waiting_uses_the_first_fall_after_becoming_eligible():
    result = timeline(status="waiting", eligible_on="2027-05-15")

    assert result["reviewTerm"] == "Fall 2027"
    assert result["applyBy"] == "2027-08-27"


def test_pending_keeps_the_fall_it_was_submitted_for():
    applied_on = datetime(2026, 8, 25, 15, 0, tzinfo=timezone.utc)
    result = timeline(status="pending", applied_on=applied_on)

    assert result["reviewTerm"] == "Fall 2026"
    assert result["applyBy"] == "2026-08-28"


def test_instructor_applies_with_the_interim_review():
    result = timeline(rank="Instructor", rank_started_on=date(2025, 8, 18), status="waiting")

    assert result["reviewTerm"] == "Spring 2027"
    assert result["applyBy"] == "2027-01-22"
    assert result["committeeTerm"] == "Fall 2027"
    assert result["isWithInterim"] is True


def test_instructor_past_the_interim_review_applies_in_the_fall():
    result = timeline(rank="Instructor", rank_started_on=date(2022, 8, 15))

    assert result["reviewTerm"] == "Fall 2027"
    assert result["isWithInterim"] is False


def test_banner_calendar_dates_are_used_when_published():
    semesters = [
        {"academic_year": 2027, "term": "fall", "starts_on": "2027-08-23", "ends_on": "2027-12-17"},
    ]
    result = timeline(semesters=semesters)

    assert result["applyBy"] == "2027-09-03"
    assert result["reviewEndsOn"] == "2027-12-17"


def test_no_timeline_when_advancement_is_unavailable():
    result = advancement_timeline(
        rank="Professor", rank_started_on=date(2013, 8, 19), status="unavailable", today=TODAY,
    )

    assert result is None


def test_rank_since_is_the_first_semester_in_rank():
    assert rank_since_label(date(2013, 8, 19)) == "Fall 2013"
    assert rank_since_label(date(2014, 1, 6)) == "Spring 2014"
    assert rank_since_label(None) is None
