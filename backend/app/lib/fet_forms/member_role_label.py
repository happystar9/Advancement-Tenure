REMOVED_LABEL = "Removed from team"


def member_role_label(role_name, is_removed=False):
    if is_removed:
        return REMOVED_LABEL

    return "Lead" if role_name == "fet_lead" else "Member"
