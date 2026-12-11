from app.lib.semester_sequence import academic_year_start, academic_year_text


def academic_year_label(value):
    if not value:
        return ""

    if hasattr(value, "year") and hasattr(value, "month"):
        year = value.year
        month = value.month
    else:
        text = str(value)[:10]
        year = int(text[0:4])
        month = int(text[5:7]) if len(text) >= 7 else 8

    return academic_year_text(academic_year_start(year, month))
