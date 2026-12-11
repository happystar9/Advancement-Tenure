from app.errors import ValidationError


def as_string(value):
    return value if isinstance(value, str) else ""


def parse_rated_criterion(value, model, rating_field, text_fields, ratings):
    if not isinstance(value, dict):
        raise ValidationError("Each criterion must be an object")

    rating = as_string(value.get(rating_field))

    if rating not in ratings:
        raise ValidationError("Rating is not valid")

    texts = {field: as_string(value.get(field)) for field in text_fields}

    return model(**texts, **{rating_field: rating}).model_dump()
