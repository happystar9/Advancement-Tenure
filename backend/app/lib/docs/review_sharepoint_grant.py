import asyncio
import json
import logging
from urllib.error import URLError
from urllib.parse import quote

from app.lib.docs.graph_client import (
    GRAPH_ROOT,
    _item_url,
    _json_body,
    _ok,
    _request,
    drive_id,
)
from app.lib.docs.graph_error import GraphError, raise_graph
from app.lib.docs.graph_items import ensure_folders
from app.lib.docs.storage_location import review_files_folder
from app.repositories.people.staff_repository import find_staff_by_role_name


def push_grant(emails, folder, owner_email, stale_folder=None):
    """Shares folder with emails and the owner only. A stale folder (an earlier path for this dossier) loses its readers."""
    owner = _clean_email(owner_email)

    if stale_folder:
        _sync_permissions(_folder_id(stale_folder), [])

    if emails:
        ensure_folders(folder)

    item_id = _folder_id(folder)

    if emails and not item_id:
        raise OSError("Could not share dossier")

    rejected = _sync_permissions(item_id, [*emails, owner])

    return {
        "group_id": None,
        "folder_path": folder,
        "status": "active" if emails else "revoked",
        "rejected": [email for email in rejected if email != owner],
    }


def grant_readers(folder, emails):
    """Adds read access for each email without removing anyone already on the folder."""
    wanted = sorted({email.strip().lower() for email in emails if isinstance(email, str) and email.strip()})

    if not wanted:
        return []

    ensure_folders(folder)
    item_id = _folder_id(folder)

    if not item_id:
        raise OSError("Could not share review folder")

    present = {_permission_email(permission) for permission in _list_permissions(item_id)}
    rejected = []

    for email in wanted:
        if email in present:
            continue

        try:
            _invite(item_id, email)
        except GraphError as error:
            if not is_rejected_recipient(error):
                raise

            rejected.append(email)

    return rejected


def grant_owner(folder, owner_email):
    email = _clean_email(owner_email)

    if not email:
        return

    item_id = _folder_id(folder)

    if not item_id:
        return

    if any(_permission_email(permission) == email for permission in _list_permissions(item_id)):
        return

    _invite(item_id, email)


def _clean_email(email):
    return email.strip().lower() if isinstance(email, str) else ""


def _folder_id(folder):
    status, _headers, body = _request(_item_url(folder, "Could not share dossier", ""))

    if status == 404:
        return None

    if not _ok(status):
        raise_graph("Could not share dossier", body, status)

    item_id = _json_body(body, "Could not share dossier").get("id")

    if not isinstance(item_id, str) or not item_id:
        raise OSError("Could not share dossier")

    return item_id


def _sync_permissions(item_id, emails):
    if not item_id:
        return []

    wanted = {email.strip().lower() for email in emails if isinstance(email, str) and email.strip()}
    present = set()

    for permission in _list_permissions(item_id):
        email = _direct_reader(permission)

        if not email:
            continue

        if email in wanted:
            present.add(email)
            continue

        _delete_permission(item_id, permission.get("id"))

    rejected = []

    for email in sorted(wanted - present):
        try:
            _invite(item_id, email)
        except GraphError as error:
            if not is_rejected_recipient(error):
                raise

            rejected.append(email)

    return rejected


def _direct_reader(permission):
    if not isinstance(permission, dict) or permission.get("inheritedFrom"):
        return ""

    roles = {str(role).lower() for role in permission.get("roles") or []}

    # Editors are admins, kept by admin_sharepoint_access; this sync only manages readers.
    if roles & {"owner", "write"}:
        return ""

    return _permission_email(permission)


def _permission_email(permission):
    sources = [permission.get("grantedToV2"), permission.get("grantedTo")]
    identities = permission.get("grantedToIdentitiesV2") or permission.get("grantedToIdentities") or []

    if isinstance(identities, list):
        sources.extend(identities)

    for source in sources:
        email = _user_email(source)

        if email:
            return email

    return ""


def _user_email(source):
    if not isinstance(source, dict):
        return ""

    for key in ("user", "siteUser"):
        account = source.get(key)

        if not isinstance(account, dict):
            continue

        for field in ("email", "userPrincipalName"):
            value = account.get(field)

            if isinstance(value, str) and "@" in value:
                return value.strip().lower()

    return ""


def _list_permissions(item_id):
    url = f"{GRAPH_ROOT}/drives/{drive_id()}/items/{quote(item_id, safe='')}/permissions"
    found = []
    seen = set()

    while url and url not in seen:
        seen.add(url)
        status, _headers, body = _request(url)

        if not _ok(status):
            raise_graph("Could not share dossier", body, status)

        payload = _json_body(body, "Could not share dossier")
        found.extend(payload.get("value") or [])
        url = payload.get("@odata.nextLink")

    return found


def _invite(item_id, email, role="read"):
    url = f"{GRAPH_ROOT}/drives/{drive_id()}/items/{quote(item_id, safe='')}/invite"
    status, _headers, body = _request(
        url,
        json.dumps({
            "recipients": [{"email": email}],
            "requireSignIn": True,
            "sendInvitation": False,
            "roles": [role],
        }).encode("utf-8"),
        "POST",
        "application/json",
    )

    if not _ok(status):
        raise_graph("Could not share dossier", body, status)


def _delete_permission(item_id, permission_id):
    if not isinstance(permission_id, str) or not permission_id:
        return

    url = (
        f"{GRAPH_ROOT}/drives/{drive_id()}/items/{quote(item_id, safe='')}"
        f"/permissions/{quote(permission_id, safe='')}"
    )
    status, _headers, body = _request(url, method="DELETE")

    if status in (200, 204, 404):
        return

    raise_graph("Could not share dossier", body, status)


logger = logging.getLogger("app")


async def share_review_folder(review_id, emails):
    folder = await review_files_folder(review_id)

    if not folder:
        raise OSError("Could not share review folder")

    await asyncio.to_thread(grant_readers, folder, emails)

    return folder


async def share_review_folder_with_role(review_id, role_name):
    """Best effort; each person's own share is retried when they open the folder."""
    people = await find_staff_by_role_name(role_name)

    try:
        await share_review_folder(review_id, [person.get("email") for person in people])
    except Exception:
        logger.exception("Could not share the review folder for review %s with %s", review_id, role_name)


SHARE_ATTEMPT_CAP = 3
RETRY_AFTER_MINUTES = (2, 10)
TEMPORARY_STATUSES = frozenset((408, 429, 500, 502, 503, 504))
TEMPORARY_CODES = frozenset(("serviceNotAvailable", "activityLimitReached", "generalException", "timeout"))
REJECTED_RECIPIENT_CODES = frozenset(("sharingFailed", "invalidRequest", "notAllowed"))
DENIED_STATUSES = frozenset((401, 403))


def _status(error):
    status = getattr(error, "status", None)

    return status if isinstance(status, int) else None


def _code(error):
    return str(getattr(error, "code", "") or "")


def _failure_label(error):
    """A short label safe to show admins: the HTTP status and Graph error code, never the raw message."""
    parts = [f"HTTP {_status(error)}" if _status(error) else "", _code(error)]

    return ", ".join(part for part in parts if part) or "unexpected error"


def is_temporary(error):
    if isinstance(error, (TimeoutError, ConnectionError)) or isinstance(error.__cause__, URLError):
        return True

    return _status(error) in TEMPORARY_STATUSES or _code(error) in TEMPORARY_CODES


def is_rejected_recipient(error):
    return not is_temporary(error) and (_code(error) in REJECTED_RECIPIENT_CODES or _status(error) == 400)


def stopped_reason(error):
    if _status(error) in DENIED_STATUSES or _code(error) == "accessDenied":
        return "The app is not allowed to change sharing on this SharePoint folder. Check the app's SharePoint permissions, then retry."

    if _status(error) == 404:
        return "The candidate's dossier folder could not be found in SharePoint. Check that the dossier exists, then retry."

    return f"SharePoint refused the share ({_failure_label(error)}) and it will not be retried automatically. Press Retry sharing to try again."


def retry_reason(error, attempts):
    status = _status(error)
    cause = f"HTTP {status}" if status else "could not reach SharePoint"

    if attempts >= SHARE_ATTEMPT_CAP:
        return f"SharePoint was unavailable ({cause}) on {attempts} tries in a row. Press Retry sharing to try again."

    wait = RETRY_AFTER_MINUTES[min(attempts, len(RETRY_AFTER_MINUTES)) - 1]

    return f"SharePoint was unavailable ({cause}). Retrying automatically in about {wait} minutes (try {attempts} of {SHARE_ATTEMPT_CAP})."


def rejected_reason(emails):
    listed = ", ".join(emails)

    return (
        f"SharePoint would not share with {listed}. This usually means the address is not a Snow College account. "
        "Everyone else on the team was shared. Fix the email, then press Retry sharing."
    )
