"""A review context like load_review_context returns, for email tests."""

from datetime import date


def person(person_id, first, last, email, **extra):
    return {"id": person_id, "firstName": first, "lastName": last, "email": email, **extra}


def member(person_id, first, last, is_lead, letter=None, form_d=None):
    return person(
        person_id, first, last, f"{first.lower()}@example.edu",
        facReviewId=person_id * 10, isLead=is_lead, letterMark=letter, formDMark=form_d, accessEndsAt=None,
        observationsSubmitted=0,
    )


def with_review(context, **review):
    return {**context, "review": {**context["review"], **review}}


def sample_context(**changes):
    context = {
        "reviewId": 7,
        "reviewType": "tenure",
        "review": {
            "lor_revised_at": None, "aa_status": "approved", "submitted_at": "2027-01-08T10:00:00",
            "lor_sent_at": None, "fet_forward": None, "at_forward": None, "provost_forward": None,
            "pres_approve": None, "at_changed_at": None, "provost_changed_at": None,
            "pres_changed_at": None, "at_recommend": True,
            "review_type": "tenure", "division": "Humanities",
        },
        "candidate": person(1, "Riley", "Park", "riley@example.edu", department="English"),
        "chairs": [person(2, "Casey", "Lin", "casey@example.edu")],
        "deans": [person(3, "Dana", "Avery", "dana@example.edu")],
        "fet": [member(4, "Sam", "Ortiz", True), member(5, "Jordan", "Lee", False)],
        "dates": {
            "dossierDue": "Friday, January 15, 2027",
            "letterDue": "Friday, March 12, 2027",
            "responseDue": "Friday, March 26, 2027",
            "packetDue": "Friday, May 7, 2027",
        },
        "due": {
            "dossierDue": date(2027, 1, 15),
            "letterDue": date(2027, 3, 12),
            "responseDue": date(2027, 3, 26),
            "packetDue": date(2027, 5, 7),
        },
    }

    return {**context, **changes}
