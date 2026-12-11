from app.lib.email.review_context import candidate_name


def test_candidate_name_joins_the_candidate_first_and_last_name():
    assert candidate_name({"candidate": {"firstName": "Laura", "lastName": "Parker"}}) == "Laura Parker"


def test_candidate_name_falls_back_to_unknown():
    assert candidate_name({"candidate": None}) == "Unknown"
    assert candidate_name({"candidate": {"firstName": "", "lastName": None}}) == "Unknown"
