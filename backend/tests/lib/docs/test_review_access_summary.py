from datetime import datetime, timezone

from app.lib.docs.review_access import group_review_access, summarize_review_access


def test_groups_members_under_one_candidate():
    now = datetime(2026, 10, 19, tzinfo=timezone.utc)
    reviews = group_review_access([
        {
            "review_id": 4,
            "review_type": "advancement",
            "candidate_first": "Jane",
            "candidate_last": "Doe",
            "status": "active",
            "last_error": None,
            "updated_at": now,
            "member_first": "Ada",
            "member_last": "Lead",
            "member_email": "ada@college.edu",
            "member_role": "fet_lead",
            "access_ends_at": datetime(2027, 4, 19, tzinfo=timezone.utc),
        },
        {
            "review_id": 4,
            "review_type": "advancement",
            "candidate_first": "Jane",
            "candidate_last": "Doe",
            "status": "active",
            "last_error": None,
            "updated_at": now,
            "member_first": "Bo",
            "member_last": "Member",
            "member_email": "bo@college.edu",
            "member_role": "fet_member",
            "access_ends_at": datetime(2026, 1, 1, tzinfo=timezone.utc),
        },
    ], now)

    assert len(reviews) == 1
    assert reviews[0]["candidateName"] == "Jane Doe"
    assert reviews[0]["sharePointStatus"] == "active"
    assert reviews[0]["members"][0]["isOpen"] is True
    assert reviews[0]["members"][1]["isOpen"] is False


def test_missing_grant_is_not_started_and_undated_access_is_closed():
    reviews = group_review_access([
        {
            "review_id": 2,
            "review_type": "tenure",
            "candidate_first": "Sam",
            "candidate_last": "Lee",
            "status": None,
            "last_error": None,
            "updated_at": None,
            "member_first": "Ada",
            "member_last": "Lead",
            "member_email": "ada@college.edu",
            "member_role": "fet_lead",
            "access_ends_at": None,
        },
    ], datetime(2026, 10, 19, tzinfo=timezone.utc))

    assert reviews[0]["sharePointStatus"] == "not_started"
    assert reviews[0]["members"][0]["isOpen"] is False
    assert reviews[0]["categories"] == ["ended"]


def _row(review_id, ends_at, **extra):
    return {
        "review_id": review_id,
        "review_type": "tenure",
        "candidate_first": "Sam",
        "candidate_last": "Lee",
        "status": "active",
        "last_error": None,
        "member_first": "Ada",
        "member_last": "Lead",
        "member_role": "fet_lead",
        "access_ends_at": ends_at,
        **extra,
    }


def test_categories_and_summary_counts_agree():
    now = datetime(2026, 10, 19, tzinfo=timezone.utc)
    later = datetime(2027, 4, 1, tzinfo=timezone.utc)
    reviews = group_review_access([
        _row(1, later),
        _row(2, datetime(2026, 11, 1, tzinfo=timezone.utc)),
        _row(3, datetime(2026, 1, 1, tzinfo=timezone.utc), status="revoked"),
        _row(4, later, is_aa_cleared=False, aa_status="pending"),
        _row(5, later, status="failed", last_error="refused"),
        _row(6, later, at_forward=True, at_changed_at=datetime(2026, 10, 1, tzinfo=timezone.utc)),
    ], now)
    by_id = {review["reviewId"]: review["categories"] for review in reviews}

    assert by_id[1] == ["open", "shared"]
    assert "ending-soon" in by_id[2]
    assert by_id[3] == ["ended"]
    assert "awaiting-aa" in by_id[4] and "shared" not in by_id[4]
    assert "problem" in by_id[5]
    assert "flagged" in by_id[6]

    summary = summarize_review_access(reviews)

    assert summary["total"] == 6
    assert summary["open"] == 5
    assert summary["ended"] == 1
    assert summary["problem"] == 1
    assert summary["flagged"] == 1
    assert summary["awaiting-aa"] == 1
    assert summary["ending-soon"] == 1
