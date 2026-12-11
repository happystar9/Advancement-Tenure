from app.repositories.people.faculty_review_query import to_faculty


def test_faculty_mapping_keeps_interim_history_and_advancement_preference():
    row = {
        "id": 12, "first_name": "Jane", "last_name": "Doe", "email": "jane@example.edu",
        "department": "Music", "division": "Fine Arts", "tenure_status": "On Track",
        "rank": "Assistant Professor", "role_name": "faculty_member", "dean_name": None,
        "chair_name": None, "has_interim_review": True, "advancement_opt_in": False,
        "advancement_opt_in_changed_at": "2026-09-29T18:00:00+00:00",
    }
    person = to_faculty(row)
    assert person["hasInterimReview"] is True
    assert person["wantsAdvancement"] is False
    assert person["advancementPreferenceChangedAt"] == row["advancement_opt_in_changed_at"]


def test_faculty_mapping_builds_photo_url_from_badger_id():
    row = {
        "id": 12, "first_name": "Jane", "last_name": "Doe", "email": "jane@example.edu",
        "department": "Music", "division": "Fine Arts", "tenure_status": "On Track",
        "rank": "Assistant Professor", "role_name": "faculty_member", "dean_name": None,
        "chair_name": None, "badger_id": "D00123456",
    }
    assert to_faculty(row)["photoUrl"] == "/api/people/photos/D00123456"
    assert to_faculty({**row, "badger_id": None})["photoUrl"] is None


def test_faculty_mapping_exposes_badger_id():
    row = {
        "id": 12, "first_name": "Jane", "last_name": "Doe", "email": "jane@example.edu",
        "department": "Music", "division": "Fine Arts", "tenure_status": "On Track",
        "rank": "Assistant Professor", "role_name": "faculty_member", "dean_name": None,
        "chair_name": None, "badger_id": "D00123456",
    }
    assert to_faculty(row)["badgerId"] == "D00123456"
