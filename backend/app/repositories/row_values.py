def prop(obj, key):
    if isinstance(obj, dict):
        return obj.get(key)

    return getattr(obj, key, None)


def number_or_0(value):
    try:
        if value is None or value is False or value == "":
            number = 0.0
        elif value is True:
            number = 1.0
        else:
            number = float(value)
    except (TypeError, ValueError):
        return 0

    if number != number or number == 0:
        return 0

    return number
