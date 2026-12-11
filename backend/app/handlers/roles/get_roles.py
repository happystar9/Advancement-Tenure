from app.lib.auth.acting import has_admin_role
from app.lib.auth.identity import identity_from_request
from app.repositories.roles.role_repository import find_all_roles


async def handle_get_roles(req):
    roles = await find_all_roles()
    identity = identity_from_request(req)

    if identity is None or has_admin_role(identity):
        return {"status": 200, "json": {"roles": roles}}

    allowed = set(identity.get("allowedRoles") or [])

    return {"status": 200, "json": {"roles": [role for role in roles if role.get("name") in allowed]}}
