def possessive(name):
    text = str(name or "").strip() or "Unknown"

    if text.endswith("s"):
        return f"{text}'"

    return f"{text}'s"


def same_faculty(actor, owner_faculty_id):
    actor_id = actor.get("facultyId") if actor else None

    if actor_id is None or owner_faculty_id is None:
        return False

    return str(actor_id) == str(owner_faculty_id)


def owned_phrase(actor, owner_faculty_id, owner_name, noun):
    if same_faculty(actor, owner_faculty_id):
        return noun

    return f"{possessive(owner_name)} {noun}"


def for_person_clause(actor, owner_faculty_id, owner_name):
    name = str(owner_name or "").strip()

    if not name or same_faculty(actor, owner_faculty_id):
        return None

    return f"for {name}"


def join_clauses(*parts):
    return " ".join(part for part in parts if part) or None


def candidate_clause(actor, review):
    if not review:
        return None

    return for_person_clause(
        actor,
        review.get("candidateId"),
        review.get("candidateName"),
    )


def packet_clause(review, destination, noun="FET packet"):
    name = str((review or {}).get("candidateName") or "").strip()

    if name:
        return f"{possessive(name)} {noun} to {destination}"

    return f"an {noun} to {destination}"


def packet_owner_clause(review, noun="FET packet"):
    name = str((review or {}).get("candidateName") or "").strip()

    if name:
        return f"on {possessive(name)} {noun}"

    return f"on an {noun}"


def action_summary(actor, verb_clause, target_clause=None):
    who = (actor or {}).get("personName") or "Unknown"

    if not target_clause:
        return f"{who} {verb_clause}."

    return f"{who} {verb_clause} {target_clause}."
