import json
from urllib.parse import quote, urlparse

from app.lib.docs.graph_client import (
    APP_FOLDER,
    GRAPH_ROOT,
    _item_url,
    _json_body,
    _ok,
    _request,
    drive_id,
    encode_storage_path,
)
from app.lib.docs.graph_error import raise_graph


def ensure_app_folder():
    status, _headers, body = _request(
        f"{GRAPH_ROOT}/drives/{drive_id()}/root/children",
        json.dumps({
            "name": APP_FOLDER,
            "folder": {},
            "@microsoft.graph.conflictBehavior": "fail",
        }).encode("utf-8"),
        "POST",
        "application/json",
    )

    if status == 409 or _ok(status):
        return

    raise_graph("Could not create the app folder", body, status)


def ensure_folders(folder):
    parent = APP_FOLDER

    for part in folder.split("/"):
        _create_child_folder(parent, part)
        parent = f"{parent}/{part}"


def item_exists(path):
    status, _headers, _body = _request(_item_url(path, "Could not save file", ""))

    if status == 404:
        return False

    if not _ok(status):
        raise OSError("Could not save file")

    return True


def sharepoint_browser_url(url):
    if not isinstance(url, str) or not url:
        return False

    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()

    return parsed.scheme == "https" and (
        host == "sharepoint.com" or host.endswith(".sharepoint.com")
    )


def item_web_url(path):
    status, _headers, body = _request(_item_url(path, "File not found", ""))

    if not _ok(status):
        raise OSError("File not found")

    url = _json_body(body, "File not found").get("webUrl")

    if not sharepoint_browser_url(url):
        raise OSError("File not found")

    return url


def item_view_link(path):
    status, _headers, body = _request(
        _item_url(path, "File not found", ":/createLink"),
        json.dumps({"type": "view", "scope": "organization"}).encode("utf-8"),
        "POST",
        "application/json",
    )

    if not _ok(status):
        raise_graph("Could not share file", body, status)

    link = _json_body(body, "Could not share file").get("link")
    url = link.get("webUrl") if isinstance(link, dict) else None

    if not sharepoint_browser_url(url):
        raise OSError("Could not share file")

    return url


def move_item(source, dest):
    status, _headers, body = _request(_item_url(source, "File not found", ""))

    if status == 404:
        raise OSError("File not found")

    if not _ok(status):
        raise_graph("Could not save file", body, status)

    item_id = _json_body(body, "Could not save file").get("id")

    if not isinstance(item_id, str) or not item_id:
        raise OSError("Could not save file")

    parent, name = dest.rsplit("/", 1)
    ensure_folders(parent)
    payload = {
        "name": name,
        "parentReference": {
            "path": f"/drives/{drive_id()}/root:/{APP_FOLDER}/{parent}",
        },
    }
    status, _headers, body = _request(
        f"{GRAPH_ROOT}/drives/{drive_id()}/items/{quote(item_id, safe='')}",
        json.dumps(payload).encode("utf-8"),
        "PATCH",
        "application/json",
    )

    if not _ok(status):
        raise_graph("Could not move file", body, status)


def list_filenames():
    return _list_children(APP_FOLDER, "")


def list_folder_files(folder):
    if not item_exists(folder):
        return []

    return _list_children(f"{APP_FOLDER}/{folder}", "")


def _create_child_folder(parent, name):
    url = (
        f"{GRAPH_ROOT}/drives/{drive_id()}/root:/"
        f"{encode_storage_path(parent)}:/children"
    )
    status, _headers, body = _request(
        url,
        json.dumps({
            "name": name,
            "folder": {},
            "@microsoft.graph.conflictBehavior": "replace",
        }).encode("utf-8"),
        "POST",
        "application/json",
    )

    if not _ok(status):
        raise_graph("Could not save file", body, status)


def _list_children(drive_path, prefix):
    url = (
        f"{GRAPH_ROOT}/drives/{drive_id()}/root:/"
        f"{encode_storage_path(drive_path)}:/children?$select=name,file,folder"
    )
    names = []
    seen = set()

    while url and url not in seen:
        seen.add(url)
        items, url = _child_page(url)

        for item in items:
            name = item.get("name")

            if not isinstance(item, dict) or not isinstance(name, str) or not name:
                continue

            if "folder" in item:
                names.extend(_list_children(f"{drive_path}/{name}", f"{prefix}{name}/"))
                continue

            names.append(f"{prefix}{name}")

    return names


def _child_page(url):
    status, _headers, body = _request(url)

    if not _ok(status):
        raise OSError("Could not list files")

    payload = _json_body(body, "Could not list files")
    items = payload.get("value")

    if not isinstance(items, list):
        raise OSError("Could not list files")

    next_url = payload.get("@odata.nextLink")

    return items, next_url if isinstance(next_url, str) and next_url else None
