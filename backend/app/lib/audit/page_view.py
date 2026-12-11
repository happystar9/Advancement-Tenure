MAX_PATH_LENGTH = 256
MAX_LABEL_LENGTH = 128


def format_role_name(role_name):
    if not role_name:
        return ""

    return " ".join(
        word[:1].upper() + word[1:]
        for word in str(role_name).split("_")
    )


def normalize_page_path(value):
    path = value.strip() if isinstance(value, str) else ""

    if not path.startswith("/"):
        return ""

    return path[:MAX_PATH_LENGTH]


def normalize_tab_label(value):
    label = value.strip() if isinstance(value, str) else ""

    return label[:MAX_LABEL_LENGTH]


def page_view_kind(value):
    if value == "login" or value == "tab":
        return value

    return "navigation"


def page_view_entry(kind, path, label=None):
    tab = (normalize_tab_label(label) or path) if kind == "tab" else ""

    def summarize(actor):
        role_label = format_role_name(actor.get("roleName"))
        person_name = actor.get("personName")

        if kind == "login":
            if role_label:
                return f"{person_name} signed in as {role_label}."

            return f"{person_name} signed in."

        if kind == "tab":
            return f"{person_name} opened {tab}."

        return f"{person_name} opened {path}."

    return {
        "action": "view",
        "tableName": "login" if kind == "login" else "page",
        "rowId": None,
        "summary": summarize,
        "details": {"kind": kind, "path": path, "tab": tab} if kind == "tab" else {"kind": kind, "path": path},
    }
