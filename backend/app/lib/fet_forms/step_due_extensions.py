from datetime import date, datetime

# FET steps an admin can move, keyed by the step id the frontend sends.
STEP_DUE_EXTENSIONS = {
    "letter": {"deadline": "letterDue", "column": "letter_due_extended_to", "label": "letter of recommendation"},
    "responses": {"deadline": "responseDue", "column": "response_due_extended_to", "label": "responses"},
    "packet": {"deadline": "packetDue", "column": "packet_due_extended_to", "label": "final FET packet"},
}


def _iso(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()[:10]

    return str(value)[:10] if value else None


def step_due_extensions(review):
    """Admin extensions by deadline key, from raw review columns or an already mapped dueExtensions dict."""
    review = review or {}
    saved = review.get("dueExtensions") or {}

    return {
        step["deadline"]: _iso(saved.get(step["deadline"]) or review.get(step["column"]))
        for step in STEP_DUE_EXTENSIONS.values()
    }
