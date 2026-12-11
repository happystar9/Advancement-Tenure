def full_name(first_name, last_name, fallback: str | None = ""):
    """First and last name, skipping blanks; the fallback when both are missing."""
    return " ".join(part for part in (first_name, last_name) if part).strip() or fallback
