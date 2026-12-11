"""Email dates and timing that Academic Affairs can change. Defaults live here; only the
values an admin changed are stored in email_setting."""

import calendar
import re

from app.errors import ValidationError

SETTING_DEFAULTS = {
    "summary_time": "07:00",
    "fri_heads_up": "14",
    "fri_coming_up": "7",
    "fri_due_soon": "2",
    "overdue_every": "7",
    "dean_warning": "2",
    "observation_week": "6",
    "fet_heads_up": "60, 30",
    "fet_coming_up": "14",
    "fet_due_soon": "7",
    "agreement_nudge": "2",
    "access_first": "14",
    "access_second": "2",
    "decision_every": "7",
    "advancement_email_date": "",
    "advancement_optin_date": "",
}

SETTING_KINDS = {
    "summary_time": "time",
    "fri_heads_up": "days",
    "fri_coming_up": "days",
    "fri_due_soon": "days",
    "overdue_every": "every",
    "dean_warning": "days",
    "observation_week": "week",
    "fet_heads_up": "day_list",
    "fet_coming_up": "days",
    "fet_due_soon": "days",
    "agreement_nudge": "weekdays",
    "access_first": "days",
    "access_second": "days",
    "decision_every": "every",
    "advancement_email_date": "month_day",
    "advancement_optin_date": "month_day",
}

NUMBER_RANGES = {
    "days": (0, 365),
    "every": (1, 60),
    "week": (1, 16),
    "weekdays": (1, 30),
}

TIME_PATTERN = re.compile(r"^(\d{1,2}):(\d{2})$")
SLASH_DATE = re.compile(r"^(\d{1,2})\s*[/-]\s*(\d{1,2})$")
WORD_DATE = re.compile(r"^([A-Za-z]+)\.?\s+(\d{1,2})$")
MONTHS = {
    name.lower(): number
    for number in range(1, 13)
    for name in (calendar.month_name[number], calendar.month_abbr[number])
}


def _whole_number(raw, kind):
    text = str(raw).strip()

    if not text.isdigit():
        raise ValidationError("Enter a whole number")

    low, high = NUMBER_RANGES[kind]
    value = int(text)

    if not low <= value <= high:
        raise ValidationError(f"Enter a number from {low} to {high}")

    return value


def _day_list(raw):
    parts = [part.strip() for part in str(raw).split(",") if part.strip()]

    if not parts:
        raise ValidationError("Enter at least one number of days")

    values = sorted({_whole_number(part, "days") for part in parts}, reverse=True)

    return values


def _time(raw):
    match = TIME_PATTERN.match(str(raw).strip())

    if not match or int(match.group(1)) > 23 or int(match.group(2)) > 59:
        raise ValidationError("Enter a time like 07:00")

    return int(match.group(1)), int(match.group(2))


def _month_day(raw):
    text = str(raw).strip()

    if not text:
        return None

    slash = SLASH_DATE.match(text)
    word = WORD_DATE.match(text)

    if slash:
        month, day = int(slash.group(1)), int(slash.group(2))
    elif word and word.group(1).lower() in MONTHS:
        month, day = MONTHS[word.group(1).lower()], int(word.group(2))
    else:
        raise ValidationError("Enter a date like March 1")

    if not 1 <= month <= 12 or not 1 <= day <= calendar.monthrange(2024, month)[1]:
        raise ValidationError("Enter a real date like March 1")

    return month, day


def parse_setting(key, raw):
    """The setting as the scheduler uses it. Raises ValidationError with a message for people."""
    kind = SETTING_KINDS[key]

    if kind == "time":
        return _time(raw)

    if kind == "month_day":
        return _month_day(raw)

    if kind == "day_list":
        return _day_list(raw)

    return _whole_number(raw, kind)


def normalize_setting(key, raw):
    """The text to store for a setting, or ValidationError when it cannot be used."""
    if key not in SETTING_KINDS:
        raise ValidationError("Unknown setting")

    kind = SETTING_KINDS[key]

    if kind == "time":
        hour, minute = _time(raw)
        return f"{hour:02d}:{minute:02d}"

    if kind == "month_day":
        month_day = _month_day(raw)
        return "" if month_day is None else f"{month_day[0]:02d}-{month_day[1]:02d}"

    if kind == "day_list":
        return ", ".join(str(item) for item in _day_list(raw))

    return str(_whole_number(raw, kind))


def effective_settings(overrides):
    """Every setting parsed, using a stored value when it is valid and the default otherwise."""
    settings = {}

    for key, default in SETTING_DEFAULTS.items():
        raw = (overrides or {}).get(key, default)

        try:
            settings[key] = parse_setting(key, raw)
        except ValidationError:
            settings[key] = parse_setting(key, default)

    return settings


DATES_GROUP = "Dates to pick"
TIMING_GROUP = "Reminder timing"

# What Academic Affairs sees on the email settings page, in order.
SETTING_INFO = {
    "advancement_email_date": (DATES_GROUP, "Advancement eligibility email", "Month and day the yearly email goes out, for example March 1. While blank, it is not sent."),
    "advancement_optin_date": (DATES_GROUP, "Advancement opt-in deadline", "Month and day faculty must apply by. Shown in that email. While blank, the email is not sent."),
    "observation_week": (DATES_GROUP, "Course observation target", "Week of the review semester whose Friday is the target for each FET member's course observation."),
    "fet_heads_up": (DATES_GROUP, "Dean FET reminder: heads up", "Days before a candidate's dossier is due. Separate several with commas."),
    "fet_coming_up": (DATES_GROUP, "Dean FET reminder: coming up", "Days before a candidate's dossier is due."),
    "fet_due_soon": (DATES_GROUP, "Dean FET reminder: due soon", "Days before a candidate's dossier is due."),
    "summary_time": (TIMING_GROUP, "Daily summary send time", "Mountain time, Monday to Friday."),
    "fri_heads_up": (TIMING_GROUP, "Heads up", "Days before a Friday deadline (dossier, letter, responses, packet)."),
    "fri_coming_up": (TIMING_GROUP, "Coming up", "Days before a Friday deadline."),
    "fri_due_soon": (TIMING_GROUP, "Due soon", "Days before a Friday deadline. A step that lands on a weekend moves to the Friday before."),
    "overdue_every": (TIMING_GROUP, "Overdue reminders repeat", "Days between overdue reminders after the first one. 7 means every Monday."),
    "dean_warning": (TIMING_GROUP, "Dean early warning", "Days before a dossier, FET letter or final packet is due that the dean is first told it is not done. Academic Affairs is told from the due date."),
    "agreement_nudge": (TIMING_GROUP, "FET agreement nudge", "Weekdays after the letter or Comprehensive Review is uploaded before a member who has not responded gets a nudge."),
    "access_first": (TIMING_GROUP, "FET access ending: first reminder", "Days before a member's access window ends."),
    "access_second": (TIMING_GROUP, "FET access ending: last reminder", "Days before a member's access window ends."),
    "decision_every": (TIMING_GROUP, "Provost and President decision reminders", "Days between reminders while a packet waits on their choice. 7 means every Monday."),
}


def settings_for_page(overrides):
    """Every setting with its stored text, default, and words for the settings page."""
    return [
        {
            "key": key,
            "group": group,
            "label": label,
            "help": help_text,
            "kind": SETTING_KINDS[key],
            "value": (overrides or {}).get(key, SETTING_DEFAULTS[key]),
            "default": SETTING_DEFAULTS[key],
        }
        for key, (group, label, help_text) in SETTING_INFO.items()
    ]


def normalize_settings(values):
    """{key: stored text} for every submitted value, or ValidationError naming the first bad one."""
    normalized = {}

    for key, raw in (values or {}).items():
        if key not in SETTING_INFO:
            raise ValidationError("Unknown setting")

        try:
            normalized[key] = normalize_setting(key, raw)
        except ValidationError as error:
            raise ValidationError(f"{SETTING_INFO[key][1]}: {error}") from error

    return normalized
