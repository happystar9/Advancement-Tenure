"""The faculty offices: a chair's scope is their department, a dean's is their division."""

OFFICE_SCOPE_FIELDS = {"department_chair": "department", "division_dean": "division"}
OFFICE_ROLES = tuple(OFFICE_SCOPE_FIELDS)


def is_office_role(role_name):
    return role_name in OFFICE_SCOPE_FIELDS


def office_scope_field(role_name):
    return OFFICE_SCOPE_FIELDS.get(role_name)


def is_acting_in_office(viewer, role_name):
    return is_office_role(role_name) and viewer.get("officeName") == role_name


def office_covers_owner(viewer, owner, role_name):
    """A chair sees dossiers in their own department, a dean in their own division."""
    field = office_scope_field(role_name)

    if field is None or viewer is None or owner is None:
        return False

    if not is_acting_in_office(viewer, role_name):
        return False

    scope = viewer.get(field)

    return bool(scope) and scope == owner.get(field)
