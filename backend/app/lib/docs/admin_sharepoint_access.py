"""Shares app-files with every admin by email, with edit access, and takes it back from former admins."""

import asyncio
import logging
from urllib.parse import quote

from app.lib.docs.graph_client import (
    APP_FOLDER,
    GRAPH_ROOT,
    _json_body,
    _ok,
    _request,
    drive_id,
    require_config,
)
from app.lib.docs.graph_error import GraphError, raise_graph
from app.lib.docs.graph_items import _child_page
from app.lib.docs.review_sharepoint_grant import (
    _delete_permission,
    _invite,
    _list_permissions,
    _permission_email,
    is_rejected_recipient,
)
from app.repositories.admin.admin_access_repository import (
    find_active_admin_emails,
    find_former_admin_emails,
)

logger = logging.getLogger("app")
ADMIN_ROLE = "write"
EDIT_ROLES = {"owner", "write"}
SYNC_EVERY_SECONDS = 600

_sync_lock = asyncio.Lock()
_pending_syncs = set()


def _clean(emails):
    return {email.strip().lower() for email in emails if isinstance(email, str) and email.strip()}


def _roles(permission):
    return {str(role).lower() for role in permission.get("roles") or []}


def _app_root_id():
    status, _headers, body = _request(f"{GRAPH_ROOT}/drives/{drive_id()}/root:/{APP_FOLDER}")

    if status == 404:
        return None

    if not _ok(status):
        raise_graph("Could not share app files with admins", body, status)

    return _json_body(body, "Could not share app files with admins").get("id")


def _child_folder_ids(item_id):
    url = f"{GRAPH_ROOT}/drives/{drive_id()}/items/{quote(item_id, safe='')}/children?$select=id,folder"
    found = []
    seen = set()

    while url and url not in seen:
        seen.add(url)
        items, url = _child_page(url)
        found.extend(item["id"] for item in items if isinstance(item, dict) and "folder" in item and item.get("id"))

    return found


def has_own_sharing(permissions):
    """A folder that inherits lists only inherited permissions; one shared on its own has direct ones."""
    return any(isinstance(permission, dict) and not permission.get("inheritedFrom") for permission in permissions)


def fix_folder(item_id, permissions, admins, former):
    """Gives each admin edit access here and removes edit access given to former admins. Returns rejected emails."""
    editors = set()

    for permission in permissions:
        email = _permission_email(permission)

        if not email or not _roles(permission) & EDIT_ROLES:
            continue

        is_former_direct_editor = (
            email in former
            and not permission.get("inheritedFrom")
            and ADMIN_ROLE in _roles(permission)
            and "owner" not in _roles(permission)
        )

        if is_former_direct_editor:
            _delete_permission(item_id, permission.get("id"))
            continue

        editors.add(email)

    rejected = []

    for email in sorted(admins - editors):
        try:
            _invite(item_id, email, ADMIN_ROLE)
        except GraphError as error:
            if not is_rejected_recipient(error):
                raise

            rejected.append(email)

    return rejected


def push_admin_access(admin_emails, former_emails):
    admins = _clean(admin_emails)
    former = _clean(former_emails) - admins
    root_id = _app_root_id()

    if not root_id:
        return []

    rejected = set()
    pending = [(root_id, True)]

    while pending:
        item_id, is_root = pending.pop()
        permissions = _list_permissions(item_id)

        if is_root or has_own_sharing(permissions):
            rejected.update(fix_folder(item_id, permissions, admins, former))

        pending.extend((child_id, False) for child_id in _child_folder_ids(item_id))

    return sorted(rejected)


def _is_configured():
    try:
        require_config()
        return True
    except RuntimeError:
        return False


async def sync_admin_sharepoint_access():
    if not _is_configured():
        return

    async with _sync_lock:
        admins = await find_active_admin_emails()
        former = await find_former_admin_emails()

        try:
            rejected = await asyncio.to_thread(push_admin_access, admins, former)
        except Exception as error:
            logger.warning("Admin SharePoint access will be retried: %s", getattr(error, "raw", "") or error)
            return

        if rejected:
            logger.warning("SharePoint could not share app files with these admins: %s", ", ".join(rejected))


def queue_admin_sharepoint_sync():
    task = asyncio.create_task(sync_admin_sharepoint_access())
    _pending_syncs.add(task)
    task.add_done_callback(_pending_syncs.discard)


async def admin_access_worker():
    while True:
        try:
            await sync_admin_sharepoint_access()
        except Exception:
            logger.exception("Admin SharePoint access scan will be retried.")

        await asyncio.sleep(SYNC_EVERY_SECONDS)
