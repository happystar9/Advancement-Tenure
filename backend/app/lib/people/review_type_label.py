from app.lib.people.ranks import NEXT_RANK, clean_rank
from app.lib.table.table_format import format_label

ADVANCEMENT_REVIEW_TYPES = {
    "advancement",
    "advancement_+_tenure",
    "advancement_+_interim",
    "advancement_and_tenure",
    "advancement_and_interim",
    "advancement_tenure",
    "advancement_interim",
}


def normalize_review_type(value):
    return (
        str(value or "")
        .strip()
        .lower()
        .replace("&", "and")
        .replace("-", "_")
        .replace(" ", "_")
    )


def is_advancement_review(review_type):
    return normalize_review_type(review_type) in ADVANCEMENT_REVIEW_TYPES


def snapshot_target_rank(review_type, current_rank):
    if not is_advancement_review(review_type):
        return None

    return NEXT_RANK.get(clean_rank(current_rank))


def resolved_target_rank(review_type, stored_target_rank=None, current_rank=None):
    stored = clean_rank(stored_target_rank)

    if stored:
        return stored

    return snapshot_target_rank(review_type, current_rank)


def format_review_type(review_type, target_rank=None):
    base = format_label(review_type)

    if base == "—" or not is_advancement_review(review_type):
        return base

    rank_text = clean_rank(target_rank)

    if not rank_text:
        return base

    if base.startswith("Advancement"):
        return f"Advancement to {rank_text}{base[len('Advancement'):]}"

    return f"{base} to {rank_text}"
