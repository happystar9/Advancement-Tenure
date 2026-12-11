from app.lib.auth.office_scope import is_acting_in_office
from app.lib.auth.roles import FET_ROLES


# Only admins see why a review was ended early; everyone else sees that it was.
def without_end_reason(team):
    return {**team, "endedEarlyReason": None}


def is_on_team(team, faculty_id):
    return any(str(member.get("id")) == str(faculty_id) for member in team.get("roster") or [])


# The teams the viewer serves on, whatever office they are acting in; a chair or dean can be on a FET outside
# their own department or division.
def teams_on_roster(teams, faculty_id):
    return [team for team in teams if team["isAaCleared"] and is_on_team(team, faculty_id)]


def is_acting_dean(viewer, role_name):
    return role_name == "division_dean" and is_acting_in_office(viewer, role_name)


# A chair sees their department. Everyone else sees only the teams they serve on,
# and FET members only once Academic Affairs has cleared the dossier.
def teams_for_viewer(teams, viewer, role_name):
    if role_name == "department_chair" and is_acting_in_office(viewer, role_name):
        return [team for team in teams if team["department"] == viewer.get("department")]

    own = [team for team in teams if is_on_team(team, viewer.get("id"))]

    if role_name in FET_ROLES:
        return [team for team in own if team["isAaCleared"]]

    return own
