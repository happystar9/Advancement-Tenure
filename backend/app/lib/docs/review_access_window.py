import calendar
from datetime import datetime, timedelta, timezone

from app.lib.auth.roles import FET_ROLES


def utcnow():
    return datetime.now(timezone.utc)


def six_months_after(moment):
    return months_after(moment, 6)


def months_after(moment, months):
    month_index = moment.month - 1 + months
    year = moment.year + month_index // 12
    month = month_index % 12 + 1
    day = min(moment.day, calendar.monthrange(year, month)[1])

    return moment.replace(year=year, month=month, day=day)


def grant_end(current_end, is_selected, months, now):
    if is_selected:
        return months_after(now, months)

    if current_end is not None and needs_new_window(current_end, now):
        return current_end

    return now - timedelta(seconds=1)


def revoke_end(current_end, now):
    if current_end is not None and needs_new_window(current_end, now):
        return current_end

    return now - timedelta(seconds=1)


def access_end_for_member(current_end, now):
    if current_end is not None:
        return current_end

    return six_months_after(now)


def needs_new_window(current_end, now):
    if current_end is None:
        return True

    moment = current_end if current_end.tzinfo else current_end.replace(tzinfo=timezone.utc)

    return moment <= now


def acting_needs_window(role_name, is_admin):
    return role_name in FET_ROLES and not is_admin
