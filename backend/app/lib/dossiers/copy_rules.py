


COPYABLE_LABELS = frozenset({
    "Cover letter",
    "Current curriculum vitae",
    "Syllabi — at least the last 3 years",
    "Sample assignments and assessments",
    "Faculty Development Plan (From the last 3 years)",
    "Self-evaluations (Forms A1 and A2)",
    "Division + department materials",
    "Service to Snow",
    "Service to the community",
    "Other",
})

COVER_LETTER_LABEL = "Cover letter"


def is_copyable_label(label):
    return label in COPYABLE_LABELS


MAX_COPY_NAME_LENGTH = 64


def hyphen_year(academic_year):
    text = str(academic_year or "")
    text = text.replace("\u2013", "-").replace("\u2014", "-").strip()

    return text or "unknown"


def copy_name_suffix(academic_year, duplicate_index=None):
    suffix = f" copied-from-{hyphen_year(academic_year)}-dossier"

    if duplicate_index and duplicate_index > 1:
        return f"{suffix}-{duplicate_index}"

    return suffix


def split_file_name(name):
    if "." not in name or name.startswith("."):
        return name, ""

    stem, extension = name.rsplit(".", 1)

    if not stem:
        return name, ""

    return stem, f".{extension}"


def fit_copy_name(original, suffix, is_file):
    if is_file:
        stem, extension = split_file_name(original)
        extra = f"{suffix}{extension}"
    else:
        stem = original
        extra = suffix

    room = MAX_COPY_NAME_LENGTH - len(extra)
    trimmed = "" if room < 1 else stem[:room].rstrip()
    fitted = f"{trimmed}{extra}"

    if not trimmed:
        fitted = fitted.lstrip()

    if len(fitted) > MAX_COPY_NAME_LENGTH:
        return fitted[:MAX_COPY_NAME_LENGTH]

    return fitted


def next_copy_name(original, taken, academic_year, is_file):
    if original.lower() not in taken:
        return original, None

    duplicate_index = 1

    while duplicate_index < 100:
        suffix = copy_name_suffix(
            academic_year,
            None if duplicate_index == 1 else duplicate_index,
        )
        candidate = fit_copy_name(original, suffix, is_file)

        if candidate.lower() not in taken:
            return candidate, original

        duplicate_index += 1

    fallback = fit_copy_name(original, copy_name_suffix(academic_year, 99), is_file)

    return fallback, original


def copyable_category_ids(source_folders, source_docs):
    ids = []

    for item in list(source_folders or []) + list(source_docs or []):
        if item.get("isSample"):
            continue

        if not is_copyable_label(item.get("label")):
            continue

        category_id = item.get("categoryId")

        if category_id and category_id not in ids:
            ids.append(category_id)

    return ids
