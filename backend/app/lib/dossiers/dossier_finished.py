from app.lib.table.final_decision import decision_fields, has_final_decision


def is_review_done(review, semesters=(), today=None):
    """A raw review row is over by the one shared rule in has_final_decision."""
    return bool(review) and has_final_decision(decision_fields(review), semesters, today)


def is_review_open(review, semesters=(), today=None):
    return bool(review) and not is_review_done(review, semesters, today)


def is_dossier_finished(dossier, review, semesters=(), today=None):
    """A dossier moves to the past once its review is over. A review ended early counts even when unsubmitted."""
    if not dossier or not review:
        return False

    if review.get("ended_early_at"):
        return True

    if not dossier.get("submittedAt"):
        return False

    return is_review_done(review, semesters, today)
