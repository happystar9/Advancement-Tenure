"""Small wording helpers shared by every email."""

from app.lib.audit.request_actor import to_person_name

REVIEW_TYPE_LABELS = {
    "advancement": "advancement",
    "tenure": "tenure",
    "interim": "interim",
    "advancement_+_tenure": "advancement and tenure",
    "advancement_+_interim": "advancement and interim",
    "advancement_and_tenure": "advancement and tenure",
    "advancement_and_interim": "advancement and interim",
}


def review_type_label(review_type):
    key = str(review_type or "").strip().lower()

    return REVIEW_TYPE_LABELS.get(key) or key.replace("_+_", " and ").replace("_", " ") or "faculty"


def greeting(person):
    first_name = str((person or {}).get("firstName") or "").strip()

    return f"Hi {first_name}," if first_name else "Hello,"


def person_with_department(person):
    name = to_person_name(person)
    department = str((person or {}).get("department") or "").strip()

    return f"{name} ({department})" if department else name


def recipient(person):
    return {"email": (person or {}).get("email"), "firstName": (person or {}).get("firstName")}


def make_email(code, kind, person, dedupe_key, subject, paragraphs, action, summary_line, review_id=None):
    """One queued email for one person, in the shape queue_email takes."""
    return {
        "code": code,
        "kind": kind,
        "recipient": recipient(person),
        "dedupeKey": dedupe_key,
        "subject": subject,
        "reviewId": review_id,
        "content": {
            "greeting": greeting(person),
            "paragraphs": [paragraph for paragraph in paragraphs if paragraph],
            "action": action,
            "summaryLine": summary_line,
        },
    }
