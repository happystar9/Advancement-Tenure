from app.lib.people.review_type_label import (
    format_review_type,
    resolved_target_rank,
    snapshot_target_rank,
)


def test_snapshot_uses_the_next_rank_only_for_advancement_tracks():
    assert snapshot_target_rank("advancement", "Assistant Professor") == "Associate Professor"
    assert snapshot_target_rank("advancement_+_tenure", "Instructor") == "Assistant Professor"
    assert snapshot_target_rank("advancement_+_interim", "Associate Professor") == "Professor"
    assert snapshot_target_rank("tenure", "Assistant Professor") is None
    assert snapshot_target_rank("interim", "Instructor") is None


def test_resolved_target_rank_prefers_the_stored_snapshot():
    assert resolved_target_rank("advancement", "Associate Professor", "Associate Professor") == "Associate Professor"
    assert resolved_target_rank("advancement", None, "Assistant Professor") == "Associate Professor"


def test_format_review_type_names_the_rank_in_advancement_labels():
    assert format_review_type("advancement", "Associate Professor") == "Advancement to Associate Professor"
    assert format_review_type("advancement_+_tenure", "Associate Professor") == (
        "Advancement to Associate Professor + Tenure"
    )
    assert format_review_type("advancement_+_interim", "Assistant Professor") == (
        "Advancement to Assistant Professor + Interim"
    )


def test_format_review_type_leaves_other_reviews_unchanged():
    assert format_review_type("tenure", "Associate Professor") == "Tenure"
    assert format_review_type("advancement") == "Advancement"
