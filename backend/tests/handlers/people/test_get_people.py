import asyncio

import pytest

from app.errors import HttpError
from app.handlers.people.people_handlers import handle_get_people
from app.request_view import RequestView


def test_people_by_role_is_admin_only():
    req = RequestView(
        query={"role": "faculty_member"},
        identity={"facultyId": 12, "allowedRoles": ["faculty_member"]},
    )

    with pytest.raises(HttpError) as error:
        asyncio.run(handle_get_people(req))

    assert error.value.status_code == 403
